# -*- coding: utf-8 -*-
"""
速度测试配置文件
"""

# API配置
API_CONFIG = {
    # "base_url": "http://172.20.41.246:32766/api/Algorithm",
    "base_url": "http://0.0.0.0:32766/api/Algorithm",
    "timeout": 30,  # 请求超时时间（秒）
    "headers": {"Content-Type": "application/json"}
}

# 测试参数配置
TEST_CONFIG = {
    # 批量测试参数
    "batch_test": {
        "num_requests": 50,  # 每个测试的请求数量
        "instance_id_start": 100,  # 实例ID起始值
        "level": 1,  # 游戏关卡
        "rand_seed": 42  # 随机种子
    },
    
    # 并发测试参数
    "concurrent_test": {
        "num_requests": 100,  # 并发请求数量
        "max_workers": 10,  # 最大并发数
        "instance_id_start": 200  # 实例ID起始值
    },
    
    # 游戏操作测试参数
    "operation_test": {
        "row": 2,  # 行坐标
        "col": 3,  # 列坐标
        "operation_type": 2  # 操作类型
    }
}

# 图表配置
PLOT_CONFIG = {
    "figure_size": (15, 10),
    "dpi": 300,
    "save_format": "png",
    "font_size": 12,
    "grid_alpha": 0.3
}

# 输出配置
OUTPUT_CONFIG = {
    "results_dir": "results",
    "charts_dir": "results",
    "log_file": "speed_test.log",
    "results_file": "speed_test_results.json"
}

# 测试场景配置
TEST_SCENARIOS = {
    "start_game": {
        "name": "启动游戏",
        "description": "测试游戏启动API的性能"
    },
    "game_operation": {
        "name": "游戏操作", 
        "description": "测试游戏操作API的性能"
    },
    "reset_game": {
        "name": "重置游戏",
        "description": "测试游戏重置API的性能"
    },
    "concurrent_start": {
        "name": "并发启动游戏",
        "description": "测试并发启动游戏的性能"
    }
} 