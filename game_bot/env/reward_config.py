"""
Match-3游戏奖励配置文件
用于管理各种奖励权重和参数，方便调整和实验
"""

# 基础奖励权重配置
BASE_WEIGHTS = {
    'target_progress': 1.0,      # 目标进度奖励权重
    'efficiency': 1.0,           # 消除效率奖励权重
    'skill_creation': 0.3,       # 技能创建奖励权重
    'board_change': 10.0,        # 棋盘变化奖励权重
    'step_efficiency': 1.,      # 步数效率奖励权重
    # 'mask_change': 0.2,          # action mask变化奖励权重
    # 'clickmask_change': 0.1,     # clickmask变化奖励权重
    # 'swapmask_change': 0.1,      # 方向交换mask变化奖励权重
    # 'difficulty_adjustment': 1.2, # 难度调整系数
    'win_bonus': 20.0,           # 胜利奖励
    'lose_penalty': -20.0,        # 失败惩罚
}

# 目标类型难度系数（暂时全部设置为1，后续根据实际难度再调整）
TARGET_DIFFICULTY_WEIGHTS = {
    '1005': 1.0,
    '1103': 1.0,
    '1104': 1.0,
    '1105': 1.0,
    '1107': 1.0,
    '1108': 1.0,
    '1109': 1.0,
    '1110': 1.0,
    '1112': 1.0,
    '1114': 1.0,
    '1116': 1.0,
    '1119': 1.0,
    '1207': 1.0,
    '1041': 1.0, # 金币
    '1305': 1.0,
    '1306': 1.0,
    '1308': 1.0,
    '1320': 1.0,
    '1331': 1.0,
    '1336': 1.0,
    '1351': 1.0,
    '1352': 1.0,
    '1370': 1.0,
    '1441': 1.0,
    '1021': 1.0,
    '1241': 1.0,
    '1312': 1.0,
    '1322': 1.0,
    '1452': 1.0,
    '2001': 1.0,
    '2003': 1.0,
    '2021': 1.0,
    '3011': 1.0,
    '3017': 1.0,
    '1260': 1.0,
    '3015': 1.0,
    '3016': 1.0,
    '3018': 1.0,
    '3019': 1.0,
    '3021': 1.0,
    '3031': 1.0,
    '3041': 1.0,
}

# 关卡难度配置
LEVEL_DIFFICULTY_CONFIG = {
    'newbie_range': (1, 50),      # 新手关卡范围
    'newbie_weight': 0.8,         # 新手关卡权重
    
    'normal_range': (51, 200),    # 普通关卡范围
    'normal_weight': 1.0,         # 普通关卡权重
    
    'hard_range': (201, 500),     # 困难关卡范围
    'hard_weight': 1.2,           # 困难关卡权重
    
    'expert_range': (501, 1000),  # 专家关卡范围
    'expert_weight': 1.5,         # 专家关卡权重
    
    'master_range': (1001, 2000), # 大师关卡范围
    'master_weight': 2.0,         # 大师关卡权重
}

# 目标复杂度配置
TARGET_COMPLEXITY_CONFIG = {
    'simple_targets': (1, 2),     # 简单目标数量范围
    'simple_weight': 1.0,         # 简单目标权重
    
    'medium_targets': (3, 4),     # 中等目标数量范围
    'medium_weight': 1.1,         # 中等目标权重
    
    'complex_targets': (5, 10),   # 复杂目标数量范围
    'complex_weight': 1.3,        # 复杂目标权重
}

# 步数效率配置
STEP_EFFICIENCY_CONFIG = {
    'critical_steps': 5,          # 临界步数
    'critical_bonus': 2.0,        # 临界步数奖励
    
    'warning_steps': 10,          # 警告步数
    'warning_bonus': 1.0,         # 警告步数奖励
    
    'normal_bonus': 0.0,          # 正常步数奖励
}

# 游戏状态配置
GAME_STATUS_CONFIG = {
    'win_status': [2, 3],         # 胜利状态码
    'lose_status': [1],           # 失败状态码
    'playing_status': [0],        # 进行中状态码
}

# 目标类型映射（根据你的实际目标类型调整）
TARGET_TYPES = [
    '1320', '1305', '1452', '3017', '3011', '1116', '1260', '1103', '1370', '1306', 
    '1112', '1041', '1109', '1005', '1105', '1351', '1308', '1336', '1108', '1107', 
    '2001', '1312', '1104', '1110', '1207', '2003', '1322', '1119', '1114', '2021', 
    '1021', '1241', '1441', '1331', '1352'
]


# 奖励计算模式
REWARD_MODES = {
    'balanced': 'balanced',       # 平衡模式：考虑所有因素
    'target_focused': 'target_focused',  # 目标导向：主要关注目标进度
    'efficiency_focused': 'efficiency_focused',  # 效率导向：主要关注消除效率
    'skill_focused': 'skill_focused',    # 技能导向：主要关注技能创建
}

# 默认配置
DEFAULT_CONFIG = {
    'mode': REWARD_MODES['balanced'],
    'base_weights': BASE_WEIGHTS,
    'target_difficulty_weights': TARGET_DIFFICULTY_WEIGHTS,
    'level_difficulty_config': LEVEL_DIFFICULTY_CONFIG,
    'target_complexity_config': TARGET_COMPLEXITY_CONFIG,
    'step_efficiency_config': STEP_EFFICIENCY_CONFIG,
    'game_status_config': GAME_STATUS_CONFIG,
    'target_types': TARGET_TYPES,
} 