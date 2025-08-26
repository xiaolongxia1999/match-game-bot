from typing import Optional
from collections import deque
import gymnasium as gym
import numpy as np
from gymnasium.spaces import Dict, Box, Discrete, MultiDiscrete
import json
import random
from game_bot.env import action_mask
from game_bot.env.match_api import start_game, game_operation, reset_game
from game_bot.env.match_reward import hamming_distance, Match3RewardCalculator
from game_bot.env.action_mask import update_direction_masks_by_board, update_direction_masks_by_elimination_and_tool, update_direction_mask_for_tool_swap
from loguru import logger


class MatchThreeEnv(gym.Env):
    """三消游戏env"""

    def __init__(self, instance_id, level=None, seed=0, level_range=None, save_step_records_path="", level_list=None):
        super().__init__()
        # 设置实例级随机数生成器（避免全局seed互相影响）
        self._py_rng = random.Random(int(instance_id) + 100)
        try:
            # numpy 新版生成器
            self._np_rng = np.random.default_rng(int(instance_id) + 100)
        except Exception:
            # 兼容性兜底
            np.random.seed(int(instance_id) + 100)
            self._np_rng = None
        self.instance_id = instance_id
        self.level_range = level_range
        self.save_step_records_path = save_step_records_path
        # 拷贝外部传入的列表，避免多个实例共享同一对象
        self.level_list = list(level_list) if level_list is not None else []
        # 使用实例级随机器打乱，避免全局随机器副作用
        if self.level_list:
            self._py_rng.shuffle(self.level_list)
        self.current_round = 0
        self.set_level(level=level)
        self.seed = seed
        self.board_row_size = 11
        self.board_col_size = 9
        self.board_layer = 3
        self.operation_type_num = 5
        self.item_type_num = 108
        
        self.action_space = MultiDiscrete([self.board_row_size * self.board_col_size * self.operation_type_num]) # 每个格子有9中操作，格子操作每局:单击=0,左=1,右=2,上=3,下=4 后面这些应该可以不用：续关道具=9,跳过结算流程=10,开始结算流程=11，一个默认状态=-1,,道具1=5,道具2=6,道具3=7,道具4=8,
        # 有三层棋盘，每个格子上有很多种元素
        self.status_trans = StatusTransform()
        
        # 初始化奖励计算器
        self.reward_calculator = Match3RewardCalculator()

        self.observation_space = Dict(
            {
                "item_type_arr": Box(low=0, high=157, shape=(self.board_layer * self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "item_group_arr": Box(low=0, high=5, shape=(self.board_layer * self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "board_mask": Box(low=0, high=1, shape=(self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "can_move_arr": Box(low=0, high=1, shape=(self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "target": Box(low=0, high=22, shape=(self.status_trans.target_num, ), dtype=np.float32), 
                "target_mask": Box(low=0, high=1, shape=(self.status_trans.target_num, ), dtype=np.int32), 
                "left_steps": Box(low=0, high=np.inf, shape=(1, ), dtype=np.int32),
                "action_mask": Box(low=0, high=1, shape=(self.board_row_size * self.board_col_size * 5, ), dtype=np.int32),
            })

        # 当前和上一个状态
        self.prev_obs = None
        self.cur_obs = None

        self.cur_action_mask = None
        self.prev_action_mask = None
        
        # 新增变量：记录当前已玩轮数
        
        # 新增：用于记录每个step的调试信息
        self.step_records = []  # 记录每个step的详细信息
        self.step_count = 0     # 当前step计数
        # 最近N局胜负记录（1=胜，0=负）用于滑动胜率
        self._recent_outcomes = deque(maxlen=100)


    def step(self, action):
        if self.cur_action_mask is None:
            prev_action_mask = self._get_action_mask(self.prev_obs) # 上一帧的action_mask
        else:
            prev_action_mask = self.cur_action_mask # 防止重复计算，直接获取上次的计算结果

        self.step_count += 1
        action = int(action[0])
        row, col, operation_type = decode_action(action, self.board_col_size, self.operation_type_num)
        logger.debug(f"可选动作数: {prev_action_mask.sum(axis=0)}, row: {row}, col: {col}, operation_type: {operation_type}")
        prev_observation = self.prev_obs.copy() if self.prev_obs is not None else None
        # 记录输入动作
        step_action = {
            'raw_action': int(action),
            'row': row,
            'col': col,
            'operation_type': operation_type,
            'operation_name': self._get_operation_name(operation_type)
        }
        step_record = {
            'step': self.step_count,
            'prev_observation': prev_observation,
            'action': step_action,
            'timestamp': None,  # 可以添加时间戳如果需要
            'level': self.level,
            'action_mask': prev_action_mask.reshape(-1, ), #作用在prev_observation上的是prev_action_mask ,可视化里面最开始读取的是这个（-1， ）shape
        }

        try:
            response = game_operation(instance_id=self.instance_id, row=row, col=col, operation_type=operation_type)
        except Exception as e:
            print(f"[error] game_operation: {e}")
            observation = self.prev_obs
            reward = 0
            terminated = True
            truncated = True
            # 记录错误信息
            step_record.update({
                'observation': observation,
                'reward': reward,
                'terminated': terminated,
                'truncated': truncated,
                'error': str(e),
                'response': None
            })

            self.step_records.append(step_record)
            if self.save_step_records_path:
                self.save_step_records(self.save_step_records_path) # TODO: 稍后看看在游戏超出步数的时候怎么保存这个日志。
            
            info = self._get_info(step_record)

            self.step_records = []


            return observation, reward, terminated, truncated, info

        observation = self._get_obs(response)
        self.cur_obs = observation
        cur_action_mask = observation['action_mask'].copy().reshape(self.board_row_size * self.board_col_size, 5)
        reward, reward_detail = self._get_reward(response, prev_action_mask, cur_action_mask)
        
        # 记录step结果
        step_record.update({
            'observation': observation,
            'reward': reward,
            'terminated': False,  # 稍后更新
            'truncated': False,
            'error': None,
            'response': response,
            'game_status': self.status_trans.get_match_game_status(response),
            'left_steps': self.status_trans.get_left_steps(response),
            'reward_detail': reward_detail
        })

        self.prev_obs = self.cur_obs # 计算完reward以后，状态更新

        if self.status_trans.get_match_game_status(response) in [0]: # TODO: 这里3还有待确认
            terminated = False
        else:
            terminated = True

        truncated = False
        # 更新terminated状态
        step_record['terminated'] = terminated
        # 保存step记录
        self.step_records.append(step_record)
        if terminated and self.save_step_records_path:
            self.save_step_records(self.save_step_records_path)

        # 在返回前计算并附加滑动胜率（若已结束一局）
        if terminated:
            game_status_val = int(step_record.get('game_status', -1))
            is_win = 1 if game_status_val == 3 else 0
            self._recent_outcomes.append(is_win)
            rolling_win_rate_100 = (sum(self._recent_outcomes) / len(self._recent_outcomes)) if len(self._recent_outcomes) > 0 else 0.0
 

        info = self._get_info(step_record)

        return observation, reward, terminated, truncated, info

    def reset(self, seed: Optional[int] = 0, options: Optional[dict] = None):
        
        super().reset(seed=seed)
        self.prev_obs = None
        self.cur_obs = None
        self.prev_action_mask = None
        self.cur_action_mask = None
        self.step_count = 0  # 重置step计数
        
        if self.seed is None:
            raise ValueError("seed不能是None！")
        
        reset_game(instance_id=self.instance_id)
        
        if options and options.get("level", None) is not None:
            self.set_level(level=int(options["level"]))
        else:
            self.set_level()

        response = start_game(instance_id=self.instance_id, level=self.level, rand_seed=self.seed)
        observation = self._get_obs(response)
        info = self._get_info()
        self.prev_obs = observation

        if options and options.get("save_records", True) and self.save_step_records_path:
            self.save_step_records(self.save_step_records_path)
        self.current_round += 1
        self.step_records = []
        
        return observation, info

    def render(self):
        pass

    def close(self):
        print(">>>>>> close!")
        pass
    
    def set_level(self, level=None):
        # 选择关卡
        if level is None:
            if self.level_range:
                if self._np_rng is not None:
                    self.level = int(self._np_rng.integers(self.level_range[0], self.level_range[1]))
                else:
                    self.level = int(np.random.randint(self.level_range[0], self.level_range[1]))
                logger.info("当前关卡选择模式：随机从给点范围内选择")

            elif self.level_list:
                self.level = self.level_list[self.current_round % len(self.level_list)]
                logger.info("当前关卡选择模式：从给点列表中轮训选择")
        else:
            self.level = level
            logger.info("当前关卡选择模式：跑指定关卡")


        logger.info(f"当前选择关卡: {self.level}")

    def valid_action_mask(self):
        action_mask = self._get_action_mask(self.prev_obs)
        return action_mask.reshape(-1, ) # shape: (N*5, )
    
    def _get_action_mask(self, obs):
        # 先知道地图的样子
        board_mask = obs['board_mask'].reshape([self.board_row_size, self.board_col_size])
        can_move_arr = obs['can_move_arr'].reshape([self.board_row_size, self.board_col_size])
        # 操作总共有5种，单击=0,左=1,右=2,上=3,下=4
        click_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        left_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        right_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        up_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        down_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        
        # 将item_group_arr还原为原始矩阵形状
        item_group_arr = obs['item_group_arr']
        if item_group_arr.ndim == 1:
            item_group_arr = item_group_arr.reshape([3, self.board_row_size, self.board_col_size])
        
        # 先只根据middleItems层的元素来看是否可以点击，只有道具可以点击
        click_mask = np.int32(item_group_arr[1] == 2).reshape(-1, )

        # 地图上不能移动的格子，不能进行任何操作
        update_direction_masks_by_board(
            board_mask, can_move_arr, item_group_arr,
            left_mask, right_mask, up_mask, down_mask,
            self.board_row_size, self.board_col_size
        )

        update_direction_masks_by_elimination_and_tool(
            item_group_arr, obs, left_mask, right_mask, up_mask, down_mask,
            self.board_row_size, self.board_col_size
        ) # 操作只发生在middle层

        # 返回动作mask
        # 将各方向的mask按顺序stack，顺序需与decode_action一致
        # 假设decode_action的operation_type_num顺序为: click, left, right, up, down
        action_mask = np.stack([
                                click_mask,    # shape: (board_row_size, board_col_size) 或 (N,)
                                left_mask,
                                right_mask,
                                up_mask,
                                down_mask
                            ], axis=-1)  # shape: (N, 5)
        
        return action_mask



    def _get_info(self, step_record=None):
        if step_record is None:
            return {}

        info = step_record
        return info
    
    def _get_obs(self, response):
        board_dict = self.status_trans.board_encoding(response)
        target_mask, target_state = self.status_trans.target_encoding(response)

        
        # 特征提取
        can_move_arr = board_dict['can_move_arr'] * board_dict['board_mask'] # 是否可移动mask
        
        observation = {
            "item_type_arr": board_dict['item_type_arr'],
            "item_group_arr": board_dict['item_group_arr'],
            "board_mask": board_dict['board_mask'],
            "can_move_arr": can_move_arr,
            "target": target_state,
            "target_mask": target_mask,
            "left_steps": np.array([self.status_trans.get_left_steps(response)], dtype=np.int32)
        }

        cur_action_mask = self._get_action_mask(observation) # 做动作后的
        observation['action_mask'] = cur_action_mask.reshape(-1, )
        return observation

    def _get_reward(self, obs, prev_action_mask=None, cur_action_mask=None):
        """使用新的智能奖励计算器"""
        reward, reward_detail = self.reward_calculator.calculate_reward(
            prev_obs=self.prev_obs,
            cur_obs=self.cur_obs,
            game_response=obs,
            level=self.level,
            step_count=self.step_count,
            prev_action_mask=prev_action_mask,
            cur_action_mask=cur_action_mask
        )
        
        # 打印详细的奖励信息
        game_status = self.status_trans.get_match_game_status(obs)
        left_steps = self.status_trans.get_left_steps(obs)
        rolling_win_rate_100 = (sum(self._recent_outcomes) / len(self._recent_outcomes)) if len(self._recent_outcomes) > 0 else 0.0
        
        logger.debug(
            f"instance_id: {self.instance_id} | "
            f"level: {self.level} | "
            f"rl step: {self.step_count}| "
            f"reward: {reward:.4f} | "
            f"target: {np.sum(self.cur_obs['target'])} |"
            f"target 种类: {np.sum(self.cur_obs['target_mask'])} |"
            f"target_progress: {reward_detail.get('target_progress', 0):.2f} | "
            f"clear efficiency: {reward_detail.get('efficiency', 0):.2f} | "
            f"skill: {reward_detail.get('skill_creation', 0):.2f} | "
            f"board_change: {reward_detail.get('board_change', 0):.2f} | "
            # f"step_efficiency: {reward_detail.get('step_efficiency', 0):.2f} | "
            f"game_end_rw: {reward_detail.get('game_end', 0)} | "
            # f"difficulty_mult: {reward_detail.get('difficulty_multiplier', 1.0):.2f} | "
            f"game left steps: {left_steps} | "
            f"game status: {game_status} | "
            f"win rate: {rolling_win_rate_100:.2f}"
        )
        
        if game_status != 0:
            print("\n")
        
        
        return reward, reward_detail

    def _get_operation_name(self, operation_type):
        """
        获取操作类型的名称
        """
        operation_names = {
            0: "点击",
            1: "左移",
            2: "右移", 
            3: "上移",
            4: "下移"
        }
        return operation_names.get(operation_type, f"未知操作({operation_type})")

    def save_step_records(self, path):
        """
        保存step记录到json文件，方便可视化调试
        """
        import json
        import os
        
        path = os.path.join(path, f"level_{self.level}_seed_{self.seed}")
        if not os.path.exists(path):
            os.makedirs(path)

        path = os.path.join(path, f"round_{self.current_round}_steps.json")
        
        # 转换numpy数组为列表以便JSON序列化
        def convert_numpy(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert_numpy(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy(item) for item in obj]
            else:
                return obj
        
        # 转换记录数据
        converted_records = convert_numpy(self.step_records)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(converted_records, f, ensure_ascii=False, indent=2)
        
        print(f"已保存 {len(self.step_records)} 步记录到 {path}")
        return path

    def get_step_summary(self):
        """
        获取step记录的摘要信息
        """
        if not self.step_records:
            return "暂无step记录"
        # self.step_records = self.step_records[1:]
        total_steps = len(self.step_records)
        total_reward = sum(record['reward'] for record in self.step_records)
        avg_reward = total_reward / total_steps if total_steps > 0 else 0
        
        # 统计操作类型分布
        operation_counts = {}
        for record in self.step_records:
            op_name = record['action']['operation_name']
            operation_counts[op_name] = operation_counts.get(op_name, 0) + 1
        
        summary = {
            'total_steps': total_steps,
            'total_reward': total_reward,
            'average_reward': avg_reward,
            'operation_distribution': operation_counts,
            'final_game_status': self.step_records[-1].get('game_status', 'unknown') if self.step_records else 'unknown'
        }
        
        return summary


################
# 状态编码
#################

class StatusTransform():
    """状态编码, 将json数据编码为数组"""
    def __init__(self):
        # 棋盘
        # 元素类型
        self.item_types = [0, 1001, 1002, 1003, 1004, 1005, 1006, 1011, 1012, 1013, 1014, 1015, 1021, 1022, 1023, 1024, 1041, 1051, 1052, 1053, 1054, 1061, 1062, 1063, 1064, 1101, 1102, 1103, 1104, 1105, 1107, 1108, 1109, 1110, 1111, 1112, 1114, 1116, 1117, 1118, 1119, 1120, 1121, 1123, 1124, 1201, 1202, 1203, 1204, 1205, 1206, 1240, 1241, 1242, 1243, 1260, 1261, 1262, 1263, 1264, 1265, 1266, 1267, 1268, 1269, 1270, 1271, 1272, 1273, 1274, 1275, 1280, 1301, 1303, 1304, 1305, 1306, 1307, 1308, 1311, 1312, 1320, 1321, 1322, 1331, 1332, 1336, 1340, 1341, 1342, 1343, 1344, 1345, 1351, 1352, 1361, 1362, 1363, 1370, 1380, 1390, 1400, 1410, 1421, 1422, 1423, 1424, 1425, 1431, 1432, 1433, 1434, 1435, 1441, 1443, 1444, 1445, 1451, 1452, 1453, 1454, 1456, 1457, 1458, 1459, 1462, 1901, 1902, 1903, 1904, 2001, 2002, 2003, 2011, 2012, 2021, 3000, 3001, 3002, 3003, 3004, 3005, 3011, 3012, 3015, 3016, 3017, 3018, 3019, 3021, 3031, 3041, 10010, 10020, 10030, 10040, 10050 ]
        self.item_name2idx = {name: i for i, name in enumerate(self.item_types)}
        self.item_idx2name = {i: name for i, name in enumerate(self.item_types)}
        self.item_name2group = {}

        for t in self.item_types:
            if t == -1 or t == 0:
                self.item_name2group[t] = 0 # 空白
            elif 1001 <= t <= 1005:
                self.item_name2group[t] = 1 # 普通元素
            elif 1011 <= t <= 1015:
                self.item_name2group[t] = 2 # 道具元素
            else:
                self.item_name2group[t] = 3 # 特殊元素
        
        # 目标
        self.target_types = ['1320', '1305', '1452', '3017', '3011', '1116', '1260', '1103', '1370', '1306', '1112', '1041', '1109', '1005', '1105', '1351', '1308', '1336', '1108', '1107', '2001', '1312', '1104', '1110', '1207', '2003', '1322', '1119', '1114', '2021', '1021', '1241', '1441', '1331', '1352']
        self.target_num = len(self.target_types)
        self.target_name2idx = {name: i for i, name in enumerate(self.target_types) }
        self.target_idx2name = {i: name for i, name in enumerate(self.target_types) }
        
        
    def board_encoding(self, obs):
        # api -> network
        board_dict = self._obs_board_json2array(obs)
        return board_dict
        
    def board_decoding(self, obs):
        pass
    
    def target_encoding(self, obs):
        target_mask, target_state = self._obs_target_json2array(obs)
        return target_mask, target_state
        
    def target_decoding(self, obs):
        pass
    
    def _obs_board_json2array(self, obs, board_row_size=11, board_col_size=9):
        # start和step的api返回结果有点不一样。
        # 提取坐标数据
        middle_items = obs['data']['info']['middleItems']
        bottom_items = obs['data']['info']['bottomItems']
        top_items = obs['data']['info']['topItems']

        item_type_arr = np.zeros((3, board_row_size, board_col_size), dtype=int)
        can_move_arr = np.zeros((3, board_row_size, board_col_size), dtype=int)
        item_group_arr = np.zeros((3, board_row_size, board_col_size), dtype=int) # 元素的大类是什么，普通元素，道具元素，特殊元素

        # 合并三个层的填充循环为一个
        for layer_idx, items in enumerate([top_items, middle_items, bottom_items]):
            for item in items:
                r, c, name = item['row'], item['col'], item['itemType']
                can_move = 1 if item['canMove'] else 0
                idx = self.item_name2idx[name]
                item_type_arr[layer_idx, r, c] = idx
                can_move_arr[layer_idx, r, c] = can_move
                item_group_arr[layer_idx, r, c] = self.item_name2group[name]
        # 生成mask，如果三层item_type_arr在同一位置全为0则为0，否则为1
        board_mask = (item_type_arr.sum(axis=0) > 0).astype(int) # 我们构造的句子为了兼容不同大小的关卡的地图，宽和高是取最大的可能的值
        

        can_move_arr = can_move_arr[0] * can_move_arr[1]
        
        return {
            "item_type_arr": item_type_arr.reshape(-1,),
            "board_mask": board_mask.reshape(-1,),
            "can_move_arr": can_move_arr.reshape(-1,),
            "item_group_arr": item_group_arr.reshape(-1,)
        }  
        

    def _obs_target_json2array(self, obs):
        # TODO: 后续改成seqence形式的编码，这样兼容性更强
        target_mask = np.zeros((self.target_num, ), dtype=int) # 当前关卡，是哪些目标；
        target_state = np.zeros((self.target_num, ), dtype=float) # 目标的数值
        targets_dict = obs['data']['info']['targets']
            
        for name, value in targets_dict.items():
            idx = self.target_name2idx[name]
            # idx = self.item_name2idx[name] # target和item现在统一编码了
            target_mask[idx] = 1
            target_state[idx] = int(value) # 目标的数值, 归一化输入到网络
        
        return target_mask, target_state
    
    def get_api_rand_seed(self, obs):
        rand_seed = obs['data']['randSeed']
        return rand_seed
    
    def get_left_steps(self, obs):
        left_steps = obs['data']['info']['leftStep']
        return left_steps

    def get_match_game_status(self, obs):
        match_game_status = obs['data']['info']['matchGameStatus']
        return match_game_status

def decode_action(action, board_col_size, operation_type_num):
    """
    将action解码为(row, col, operation_type)
    :param action: 动作编号（int）
    :param board_col_size: 棋盘列数
    :param operation_type_num: 操作类型数量
    :return: (row, col, operation_type)
    """
    position = action // operation_type_num
    operation_type = action % operation_type_num
    row = position // board_col_size
    col = position % board_col_size
    return row, col, operation_type


# INSERT_YOUR_CODE
class Match3JsonExtractor:
    """
    专门用于提取三消API返回json信息的工具类
    """

    @staticmethod
    def get_rand_seed(obs):
        """
        获取随机种子
        """
        return obs.get('data', {}).get('randSeed', None)

    @staticmethod
    def get_left_steps(obs):
        """
        获取剩余步数
        """
        return obs.get('data', {}).get('info', {}).get('leftStep', None)

    @staticmethod
    def get_targets_dict(obs):
        """
        获取目标字典
        """
        return obs.get('data', {}).get('info', {}).get('targets', {})

    @staticmethod
    def get_middle_items(obs):
        """
        获取middleItems列表
        """
        return obs.get('data', {}).get('info', {}).get('middleItems', [])

    @staticmethod
    def get_top_items(obs):
        """
        获取topItems列表
        """
        return obs.get('data', {}).get('info', {}).get('topItems', [])

    @staticmethod
    def get_bottom_items(obs):
        """
        获取bottomItems列表
        """
        return obs.get('data', {}).get('info', {}).get('bottomItems', [])

    @staticmethod
    def get_match_game_status(obs):
        """
        获取游戏状态
        """
        return obs.get('data', {}).get('info', {}).get('matchGameStatus', None)

    @staticmethod
    def get_item_clear_count(obs):
        """
        获取消除道具数
        """
        return obs.get('data', {}).get('info', {}).get('itemClearCount', None)

    @staticmethod
    def get_skill_create_count(obs):
        """
        获取技能生成数
        """
        return obs.get('data', {}).get('info', {}).get('skillCreateCount', None)

    @staticmethod
    def get_all_items(obs):
        """
        获取所有层的item，返回dict: {'top': [...], 'middle': [...], 'bottom': [...]}
        """
        return {
            'top': Match3JsonExtractor.get_top_items(obs),
            'middle': Match3JsonExtractor.get_middle_items(obs),
            'bottom': Match3JsonExtractor.get_bottom_items(obs)
        }

    @staticmethod
    def get_item_type_arr(obs, layer='middle'):
        """
        获取指定层的itemType二维数组
        :param obs: json对象
        :param layer: 'top'/'middle'/'bottom'
        :return: itemType二维数组
        """
        items = Match3JsonExtractor.get_all_items(obs).get(layer, [])
        if not items:
            return []
        # 计算最大行列
        max_row = max(item.get('row', 0) for item in items)
        max_col = max(item.get('col', 0) for item in items)
        arr = [[0 for _ in range(max_col + 1)] for _ in range(max_row + 1)]
        for item in items:
            row = item.get('row', 0)
            col = item.get('col', 0)
            arr[row][col] = item.get('itemType', 0)
        return arr

    @staticmethod
    def get_can_move_arr(obs, layer='middle'):
        """
        获取指定层的canMove二维数组
        :param obs: json对象
        :param layer: 'top'/'middle'/'bottom'
        :return: canMove二维数组
        """
        items = Match3JsonExtractor.get_all_items(obs).get(layer, [])
        if not items:
            return []
        max_row = max(item.get('row', 0) for item in items)
        max_col = max(item.get('col', 0) for item in items)
        arr = [[False for _ in range(max_col + 1)] for _ in range(max_row + 1)]
        for item in items:
            row = item.get('row', 0)
            col = item.get('col', 0)
            arr[row][col] = item.get('canMove', False)
        return arr
