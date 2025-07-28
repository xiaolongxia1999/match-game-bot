import numpy as np
from typing import Dict, Tuple, List, Optional
import json
from .reward_config import DEFAULT_CONFIG, REWARD_MODES


def hamming_distance(mat1: np.ndarray, mat2: np.ndarray) -> int:
    """计算两个矩阵的汉明距离"""
    if mat1.shape != mat2.shape:
        raise ValueError("两个矩阵的形状必须相同")
    return int(np.sum(mat1 != mat2))


class Match3RewardCalculator:
    """Match-3游戏奖励计算器"""
    
    def __init__(self, config: Dict = None):
        """
        初始化奖励计算器
        
        Args:
            config: 配置字典，如果为None则使用默认配置
        """
        # 使用配置或默认配置
        self.config = config if config is not None else DEFAULT_CONFIG
        self.mode = self.config.get('mode', REWARD_MODES['balanced'])
        
        # 从配置中加载权重
        self.base_weights = self.config.get('base_weights', {})
        self.target_difficulty_weights = self.config.get('target_difficulty_weights', {})
        self.level_difficulty_config = self.config.get('level_difficulty_config', {})
        self.target_complexity_config = self.config.get('target_complexity_config', {})
        self.step_efficiency_config = self.config.get('step_efficiency_config', {})
        self.game_status_config = self.config.get('game_status_config', {})
        self.target_types = self.config.get('target_types', [])
        
        # 根据模式调整权重
        self._adjust_weights_by_mode()
        
        # 关卡难度系数（基于关卡编号）
        self.level_difficulty_weights = self._calculate_level_difficulty_weights()
    
    def _adjust_weights_by_mode(self):
        """根据模式调整权重"""

        # TODO: 下面这些还没有尝试过
        if self.mode == REWARD_MODES['target_focused']:
            # 目标导向模式：增加目标进度权重，减少其他权重
            self.base_weights['target_progress'] *= 2.0
            self.base_weights['efficiency'] *= 0.5
            self.base_weights['skill_creation'] *= 0.5
            self.base_weights['board_change'] *= 0.3
            
        elif self.mode == REWARD_MODES['efficiency_focused']:
            # 效率导向模式：增加效率权重
            self.base_weights['efficiency'] *= 2.0
            self.base_weights['step_efficiency'] *= 1.5
            self.base_weights['target_progress'] *= 0.8
            
        elif self.mode == REWARD_MODES['skill_focused']:
            # 技能导向模式：增加技能创建权重
            self.base_weights['skill_creation'] *= 2.0
            self.base_weights['board_change'] *= 1.5
            self.base_weights['target_progress'] *= 0.7
    
    def _calculate_level_difficulty_weights(self) -> Dict[int, float]:
        """计算关卡难度权重"""
        weights = {}
        config = self.level_difficulty_config
        
        for level in range(1, 2000):  # 假设最大关卡数
            if level <= config['newbie_range'][1]:
                weights[level] = config['newbie_weight']
            elif level <= config['normal_range'][1]:
                weights[level] = config['normal_weight']
            elif level <= config['hard_range'][1]:
                weights[level] = config['hard_weight']
            elif level <= config['expert_range'][1]:
                weights[level] = config['expert_weight']
            else:
                weights[level] = config['master_weight']
        return weights
    
    def calculate_reward(self, 
                        prev_obs: Dict, 
                        cur_obs: Dict, 
                        game_response: Dict,
                        level: int,
                        step_count: int,
                        prev_action_mask: Optional[np.ndarray] = None,
                        cur_action_mask: Optional[np.ndarray] = None) -> Tuple[float, Dict]:
        """
        计算综合奖励
        
        Args:
            prev_obs: 前一个观察状态
            cur_obs: 当前观察状态
            game_response: 游戏API响应
            level: 当前关卡
            step_count: 当前步数
            prev_action_mask: 上一步action mask
            cur_action_mask: 当前action mask
            
        Returns:
            (reward, reward_detail)
        """
        reward = 0.0
        reward_detail = {}
        
        # 统计可选动作数
        num_available_skill_actions = int(np.sum(prev_action_mask[:, 0]))
        num_available_swap_actions = int(np.sum(prev_action_mask[:, 1:5]))
        num_available_actions = num_available_skill_actions + num_available_swap_actions

        # 1. 目标进度奖励（考虑目标难度+action mask归一化）
        target_reward = self._calculate_target_progress_reward(prev_obs, cur_obs, level)
        # target_reward_norm = target_reward / max(num_available_actions, 1)
        target_reward_norm = target_reward 
        reward += target_reward_norm * self.base_weights['target_progress']
        reward_detail['target_progress'] = target_reward_norm * self.base_weights['target_progress']

        # 2. 消除效率奖励
        efficiency_reward = self._calculate_efficiency_reward(game_response, prev_obs, cur_obs, cur_action_mask)
        reward += efficiency_reward * self.base_weights['efficiency']
        reward_detail['efficiency'] = efficiency_reward * self.base_weights['efficiency']

        # 3. 技能创建奖励（归一化）
        skill_reward = self._calculate_skill_reward(game_response)
        skill_reward_norm = skill_reward / max(num_available_skill_actions, 1)
        reward += skill_reward_norm * self.base_weights['skill_creation']
        reward_detail['skill_creation'] = skill_reward_norm * self.base_weights['skill_creation']

        # 4. 棋盘变化奖励（归一化）
        board_change_reward = self._calculate_board_change_reward(prev_obs, cur_obs)
        board_change_reward_norm = board_change_reward / (np.log(num_available_actions + 1) + 1)
        reward += board_change_reward_norm * self.base_weights['board_change']
        reward_detail['board_change'] = board_change_reward_norm * self.base_weights['board_change']

        # 6. 游戏结束奖励（绝地反击加成）
        game_end_reward = self._calculate_game_end_reward(game_response, level)

        # 绝地反击：可选动作极少时胜利，奖励加成
        game_status = game_response.get('data', {}).get('info', {}).get('matchGameStatus', 0)
        if game_status in self.game_status_config.get('win_status', []) and num_available_actions <= 3:
            game_end_reward += 2.0  # 绝地反击加成
        reward += game_end_reward
        reward_detail['game_end'] = game_end_reward

        return round(reward, 4), reward_detail
    
    def _calculate_target_progress_reward(self, prev_obs: Dict, cur_obs: Dict, level: int) -> float:
        """计算目标进度奖励（考虑目标难度）"""
        prev_targets = prev_obs['target'] * prev_obs['target_mask']
        cur_targets = cur_obs['target'] * cur_obs['target_mask']
        
        target_progress = 0.0
        # total_target_weight = 0.0
        
        for i in range(len(prev_targets)):
            if prev_obs['target_mask'][i] > 0:  # 只考虑激活的目标
                target_id = str(self._get_target_id_by_index(i))

                # difficulty_weight = self.target_difficulty_weights.get(target_id, 1.0)
                
                progress = prev_targets[i] - cur_targets[i]

                if progress >= 0:
                    # target_progress += progress * difficulty_weight
                    target_progress += progress
                else:
                    # 如果是收集任务那么 progress就是负数
                    target_progress += (-progress / 20.) # 缩小一下reward
                
                # total_target_weight += difficulty_weight
        
        # # 归一化目标进度奖励，加权平均
        # if total_target_weight > 0:
        #     target_progress = target_progress / total_target_weight
        
        return target_progress
    
    def _calculate_efficiency_reward(self, game_response: Dict, prev_obs: Dict, cur_obs: Dict, action_mask: Optional[np.ndarray] = None) -> float:
        """计算消除效率奖励，结合action mask信息"""
        # 获取消除的元素数量
        item_clear_count = game_response.get('data', {}).get('info', {}).get('itemClearCount', 0)
        
        # 统计可选动作数（action_mask: shape (N, 5)）
        num_available_actions = None
        if action_mask is not None:
            # action_mask shape: (N, 5) 或 (N*5,)
            if action_mask.ndim == 2:
                num_available_actions = int(np.sum(action_mask))
            elif action_mask.ndim == 1:
                num_available_actions = int(np.sum(action_mask))
            else:
                num_available_actions = 1
        else:
            num_available_actions = 1  # 若无mask则不归一化
        
        # 效率 = 消除数量 / 可选动作数
        efficiency = item_clear_count / max(num_available_actions, 1)

        return efficiency
    
    def _calculate_skill_reward(self, game_response: Dict) -> float:
        """计算技能创建奖励"""
        skill_create_count = game_response.get('data', {}).get('info', {}).get('skillCreateCount', 0)
        return float(skill_create_count)
    
    def _calculate_board_change_reward(self, prev_obs: Dict, cur_obs: Dict) -> float:
        """计算棋盘变化奖励"""
        # 归一化的棋盘变化程度
        total_cells = prev_obs['item_type_arr'].shape[0]
        board_change = hamming_distance(prev_obs['item_type_arr'], cur_obs['item_type_arr'])
        normalized_change = board_change / total_cells
        return normalized_change
    
    def _calculate_step_efficiency_reward(self, game_response: Dict, step_count: int) -> float:
        """计算步数效率奖励"""
        left_steps = game_response.get('data', {}).get('info', {}).get('leftStep', 0)
        config = self.step_efficiency_config
        
        # 根据配置计算步数效率奖励
        if left_steps <= config['critical_steps']:
            return config['critical_bonus']
        elif left_steps <= config['warning_steps']:
            return config['warning_bonus']
        else:
            return config['normal_bonus']
    
    def _calculate_game_end_reward(self, game_response: Dict, level: int) -> float:
        """计算游戏结束奖励"""
        game_status = game_response.get('data', {}).get('info', {}).get('matchGameStatus', 0)
        left_steps = game_response.get('data', {}).get('info', {}).get('leftStep', 0)
        config = self.game_status_config
        
        if game_status in config['win_status']:  # 胜利
            # 胜利奖励 + 剩余步数奖励
            win_reward = self.base_weights['win_bonus']
            step_bonus = left_steps * 0.5  # 剩余步数越多越好
            return win_reward + step_bonus
        elif game_status in config['lose_status']:  # 失败
            return self.base_weights['lose_penalty']
        else:
            return 0.0
    
    def _get_difficulty_multiplier(self, level: int, cur_obs: Dict) -> float:
        """获取难度调整系数"""
        # 基础关卡难度
        level_weight = self.level_difficulty_weights.get(level, 1.0)
        
        # 目标复杂度调整
        active_targets = np.sum(cur_obs['target_mask'])
        config = self.target_complexity_config
        
        if active_targets >= config['complex_targets'][0]:
            target_complexity = config['complex_weight']
        elif active_targets >= config['medium_targets'][0]:
            target_complexity = config['medium_weight']
        else:
            target_complexity = config['simple_weight']
        
        return level_weight * target_complexity
    
    def _get_target_id_by_index(self, index: int) -> str:
        """根据索引获取目标ID"""
        if 0 <= index < len(self.target_types):
            return self.target_types[index]
        return '1005'  # 默认返回普通元素

    def _calculate_clickmask_change_reward(self, prev_mask, cur_mask):
        """计算clickmask（第0列）变化奖励
        """
        if prev_mask is None or cur_mask is None:
            return 0.0
        prev_click = np.sum(prev_mask[:, 0])
        cur_click = np.sum(cur_mask[:, 0])
        #  click表示道具，道具变多说明是生成了，变少说明是用掉了，用掉了也是好事，生成了也是好事。
        # 不变就不加分，如果用掉或者生成就加分，那么变多加分有可能导致不去使用道具，减少加分可能导致不去生成道具。
        return float(cur_click - prev_click)

    def _calculate_swapmask_change_reward(self, prev_mask, cur_mask):
        """计算swapmask（第1~4列）变化奖励"""
        if prev_mask is None or cur_mask is None:
            return 0.0
        prev_swap = np.sum(prev_mask[:, 1:5])
        cur_swap = np.sum(cur_mask[:, 1:5])
        return float(cur_swap - prev_swap)


# 为了保持向后兼容，保留原有的简单函数
def calculate_simple_reward(prev_obs: Dict, cur_obs: Dict, game_response: Dict, level: int) -> Tuple[float, Dict]:
    """简单的奖励计算函数（保持原有逻辑）"""
    calculator = Match3RewardCalculator()
    return calculator.calculate_reward(prev_obs, cur_obs, game_response, level, 0)