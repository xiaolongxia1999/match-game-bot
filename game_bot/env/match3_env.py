from typing import Optional
import gymnasium as gym
import numpy as np
from gymnasium.spaces import Dict, Box, Discrete, MultiDiscrete
import json

from game_bot.env.match_api import start_game, game_operation, reset_game
from game_bot.env.match_reward import hamming_distance
from game_bot.env.action_mask import update_direction_masks_by_board, update_direction_masks_by_elimination_and_tool, update_direction_mask_for_tool_swap

# 定义基础URL
BASE_URL = "http://172.20.41.246:32766/api/Algorithm"


class MatchThreeEnv(gym.Env):
    """三消游戏env"""

    def __init__(self, instance_id, level=None, seed=0, level_range=None, save_step_records_path=""):
        super().__init__()
        self.instance_id = instance_id
        self.level_range = level_range
        self.save_step_records_path = save_step_records_path
        if level is None:
            self.level = np.random.randint(self.level_range[0], self.level_range[1])
        else:
            self.level = level
        self.seed = seed
        self.board_row_size = 11
        self.board_col_size = 9
        self.board_layer = 3
        self.operation_type_num = 5
        self.item_type_num = 108
        
        self.action_space = MultiDiscrete([self.board_row_size * self.board_col_size * self.operation_type_num]) # 每个格子有9中操作，格子操作每局:单击=0,左=1,右=2,上=3,下=4 后面这些应该可以不用：续关道具=9,跳过结算流程=10,开始结算流程=11，一个默认状态=-1,,道具1=5,道具2=6,道具3=7,道具4=8,
        # 有三层棋盘，每个格子上有很多种元素
        self.status_trans = StatusTransform()

        self.observation_space = Dict(
            {
                "item_type_arr": Box(low=0, high=157, shape=(self.board_layer * self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "item_group_arr": Box(low=0, high=5, shape=(self.board_layer * self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "board_mask": Box(low=0, high=1, shape=(self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "can_move_arr": Box(low=0, high=1, shape=(self.board_row_size * self.board_col_size, ), dtype=np.int32),
                "target": Box(low=0, high=22, shape=(self.status_trans.target_num, ), dtype=np.float32), 
                "target_mask": Box(low=0, high=1, shape=(self.status_trans.target_num, ), dtype=np.int32), 
                "left_steps": Box(low=0, high=np.inf, shape=(1, ), dtype=np.int32),
            })

        # 当前和上一个状态
        self.prev_obs = None
        self.cur_obs = None
        
        self.episode = 0
        # 新增变量：记录当前已玩轮数
        self.current_round = 0
        
        # 新增：用于记录每个step的调试信息
        self.step_records = []  # 记录每个step的详细信息
        self.step_count = 0     # 当前step计数


    def step(self, action):
        self.episode += 1
        self.step_count += 1
        action = int(action[0])
        row, col, operation_type = decode_action(action, self.board_col_size, self.operation_type_num)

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
        }

        try:
            response = game_operation(instance_id=self.instance_id, row=row, col=col, operation_type=operation_type)
        except Exception as e:
            print(f"[error] game_operation: {e}")
            observation = self.prev_obs
            reward = 0
            terminated = True
            truncated = True
            info = self._get_info()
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
            self.save_step_records(self.save_step_records_path)
            self.step_records = []

            return observation, reward, terminated, truncated, info

        observation = self._get_obs(response)
        self.cur_obs = observation
        info = self._get_info()
        reward, reward_detail = self.calcu_reward(response)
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

        return observation, reward, terminated, truncated, info

    # def reset(self, instance_id=None, level=None, seed=None):
    def reset(self, seed: Optional[int] = 0, options: Optional[dict] = None):
        super().reset(seed=seed)
        self.prev_obs = None
        self.cur_obs = None
        self.episode = 0
        self.step_count = 0  # 重置step计数
        
        if self.seed is None:
            raise ValueError("seed不能是None！")
        
        reset_game(instance_id=self.instance_id)
        if self.level_range is not None:
            self.level = np.random.randint(self.level_range[0], self.level_range[1])

        response = start_game(instance_id=self.instance_id, level=self.level, rand_seed=self.seed)
        observation = self._get_obs(response)
        info = self._get_info()
        self.prev_obs = observation

        import os
        if not os.path.exists("./rollout_obs"):
            os.makedirs("./rollout_obs")
        
        self.current_round += 1

        self.step_records = []
        
        return observation, info

    def render(self):
        pass

    def close(self):
        print(">>>>>> close!")
        pass
    
    def valid_action_mask(self):
        
        # 先知道地图的样子
        board_mask = self.prev_obs['board_mask'].reshape([self.board_row_size, self.board_col_size])
        can_move_arr = self.prev_obs['can_move_arr'].reshape([self.board_row_size, self.board_col_size])
        # 操作总共有5种，单击=0,左=1,右=2,上=3,下=4
        click_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        left_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        right_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        up_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        down_mask = np.zeros((self.board_row_size * self.board_col_size, ), dtype=np.int32)
        
        # 将item_group_arr还原为原始矩阵形状
        item_group_arr = self.prev_obs['item_group_arr']
        if item_group_arr.ndim == 1:
            item_group_arr = item_group_arr.reshape([3, self.board_row_size, self.board_col_size])
        
        # 先只根据middleItems层的元素来看是否可以点击，只有道具可以点击
        click_mask = np.int32(item_group_arr[1] == 2).reshape(-1, )

        update_direction_masks_by_board(
            board_mask, can_move_arr,
            left_mask, right_mask, up_mask, down_mask,
            self.board_row_size, self.board_col_size
        )

        # 获取当前棋盘的元素类型
        item_type_arr_middle = self.prev_obs['item_type_arr'].reshape(3, self.board_row_size, self.board_col_size)[1]

        update_direction_masks_by_elimination_and_tool(
            item_group_arr, item_type_arr_middle, left_mask, right_mask, up_mask, down_mask,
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
        # print(">>>>> action_mask: ", action_mask)
        return action_mask.reshape(-1, )
 
    def _get_info(self):
        info = {}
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
        return observation

    def calcu_reward(self, obs):
        reward = 0
        target_type = "eliminate" # 消除 or 收集
        reward_detail = {}
        # 目标情况
        game_status = self.status_trans.get_match_game_status(obs)
        if target_type == "eliminate":
            target_clear_score = 1
            item_clear_score = 0.05
            skill_create_score = 0.2
            ham_dis_score = 2
            game_win_score = 10
            game_lose_score = -10

            # 如果目标是消除指定数量的元素
            prev_target_all_count = int(np.sum(self.prev_obs['target'] * self.prev_obs['target_mask']))
            cur_target_all_count = int(np.sum(self.cur_obs['target'] * self.cur_obs['target_mask']))
            diff = prev_target_all_count - cur_target_all_count
            reward += (diff * target_clear_score)
            reward_detail["prev_target_all_count"] = prev_target_all_count
            reward_detail["cur_target_all_count"] = cur_target_all_count
            # TODO: 如果目标是采集金币数量, 这个先不考虑！
            # 消除情况
            ham_dis = hamming_distance(self.prev_obs['item_type_arr'], self.cur_obs['item_type_arr'])
            reward_detail["ham_dis"] = ham_dis
            # TODO: 增加api返回的状态。
            item_clear_count = Match3JsonExtractor.get_item_clear_count(obs)
            skill_create_count = Match3JsonExtractor.get_skill_create_count(obs)
            reward += (item_clear_count * item_clear_score)
            reward += (skill_create_count * skill_create_score)

            # TODO: 后续可以调一下归一化系数
            ham_dis = ham_dis / (self.board_col_size * self.board_row_size) * ham_dis_score
            reward += ham_dis
            
            # 胜利情况
            if game_status in [2, 3]: # TODO: 这个得进一步确认
                # 胜利
                reward += game_win_score
                reward += self.status_trans.get_left_steps(obs) # 剩余步数越多越好
            
            elif game_status in [1]:
                # 失败
                reward += game_lose_score
        elif target_type == "collect_gold":
            pass
        else:
            raise ValueError(f"Undefined target type: {target_type} !!!")

 
        print(
            f"level: {self.level} | "
            f"reward: {reward:.4f} | "
            f"diff: {diff:.4f} | "
            f"ham: {ham_dis:.4f} | "
            f"prev target: {prev_target_all_count} | "
            f"cur target: {cur_target_all_count} | "
            f"item clear: {item_clear_count} | "
            f"skill create: {skill_create_count} | "
            f"left steps: {self.status_trans.get_left_steps(obs)} | "
            f"game status: {game_status}"
        )
        if game_status != 0:
            print("\n")

        return round(reward, 4), reward_detail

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

        path = os.path.join(path, f"round_{self.current_round-1}_steps.json")
        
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
