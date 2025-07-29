# -*- coding: utf-8 -*-
"""
主速度测试文件
使用配置文件管理测试参数
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.test_config import API_CONFIG, TEST_CONFIG, PLOT_CONFIG, OUTPUT_CONFIG, TEST_SCENARIOS
from speed_test import APISpeedTester
import json
import logging
from datetime import datetime

def setup_logging():
    """设置日志"""
    # 获取speed_testing目录的路径
    speed_testing_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_file = os.path.join(speed_testing_dir, OUTPUT_CONFIG["results_dir"], OUTPUT_CONFIG["log_file"])
    
    # 确保日志目录存在
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def ensure_directories():
    """确保输出目录存在"""
    # 获取speed_testing目录的路径
    speed_testing_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_dir = os.path.join(speed_testing_dir, OUTPUT_CONFIG["results_dir"])
    charts_dir = os.path.join(speed_testing_dir, OUTPUT_CONFIG["charts_dir"])
    
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(charts_dir, exist_ok=True)

def run_speed_tests():
    """运行速度测试"""
    logger = setup_logging()
    ensure_directories()
    
    logger.info("开始速度测试...")
    
    # 创建测试器实例
    tester = APISpeedTester(base_url=API_CONFIG["base_url"])
    results = {}
    
    try:
        # 测试1: 启动游戏
        logger.info("测试1: 启动游戏API...")
        config = TEST_CONFIG["batch_test"]
        start_times = tester.test_batch_requests(
            tester.start_game, 
            config["num_requests"], 
            instance_id=config["instance_id_start"], 
            level=config["level"], 
            rand_seed=config["rand_seed"]
        )
        start_analysis = tester.analyze_performance(start_times, TEST_SCENARIOS["start_game"]["name"])
        tester.print_analysis(start_analysis)
        results["启动游戏"] = start_analysis
        
        # 测试2: 游戏操作
        logger.info("测试2: 游戏操作API...")
        # 先启动一个游戏
        tester.start_game(instance_id=config["instance_id_start"]+1, level=config["level"], rand_seed=config["rand_seed"])
        operation_config = TEST_CONFIG["operation_test"]
        operation_times = tester.test_batch_requests(
            tester.game_operation, 
            config["num_requests"], 
            instance_id=config["instance_id_start"]+1, 
            row=operation_config["row"], 
            col=operation_config["col"], 
            operation_type=operation_config["operation_type"]
        )
        operation_analysis = tester.analyze_performance(operation_times, TEST_SCENARIOS["game_operation"]["name"])
        tester.print_analysis(operation_analysis)
        results["游戏操作"] = operation_analysis
        
        # 测试3: 重置游戏
        logger.info("测试3: 重置游戏API...")
        reset_times = tester.test_batch_requests(
            tester.reset_game, 
            config["num_requests"], 
            instance_id=config["instance_id_start"]+2
        )
        reset_analysis = tester.analyze_performance(reset_times, TEST_SCENARIOS["reset_game"]["name"])
        tester.print_analysis(reset_analysis)
        results["重置游戏"] = reset_analysis
        
        # 测试4: 并发测试
        logger.info("测试4: 并发请求...")
        concurrent_config = TEST_CONFIG["concurrent_test"]
        concurrent_times = tester.test_concurrent_requests(
            tester.start_game, 
            concurrent_config["num_requests"], 
            concurrent_config["max_workers"], 
            instance_id=concurrent_config["instance_id_start"], 
            level=config["level"], 
            rand_seed=config["rand_seed"]
        )
        concurrent_analysis = tester.analyze_performance(concurrent_times, TEST_SCENARIOS["concurrent_start"]["name"])
        tester.print_analysis(concurrent_analysis)
        results["并发启动游戏"] = concurrent_analysis
        
        # 绘制图表
        logger.info("生成性能图表...")
        speed_testing_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        charts_dir = os.path.join(speed_testing_dir, OUTPUT_CONFIG["charts_dir"])
        
        for test_name, analysis in results.items():
            if "启动游戏" in test_name:
                tester.plot_performance(start_times, test_name, charts_dir)
            elif "游戏操作" in test_name:
                tester.plot_performance(operation_times, test_name, charts_dir)
            elif "重置游戏" in test_name:
                tester.plot_performance(reset_times, test_name, charts_dir)
            elif "并发启动游戏" in test_name:
                tester.plot_performance(concurrent_times, test_name, charts_dir)
        
        # 保存结果
        speed_testing_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        results_file = os.path.join(speed_testing_dir, OUTPUT_CONFIG["results_dir"], OUTPUT_CONFIG["results_file"])
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"测试完成！结果已保存到 {results_file}")
        return results
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {str(e)}")
        raise

def main():
    """主函数"""
    print("="*60)
    print("API速度测试工具")
    print("="*60)
    print(f"API地址: {API_CONFIG['base_url']}")
    print(f"测试配置: {TEST_CONFIG}")
    print("="*60)
    
    try:
        results = run_speed_tests()
        print("\n测试完成！")
        print(f"结果文件: {OUTPUT_CONFIG['results_dir']}/{OUTPUT_CONFIG['results_file']}")
        print(f"图表文件: {OUTPUT_CONFIG['charts_dir']}/")
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main()) 