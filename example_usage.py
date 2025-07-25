#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用示例：展示如何在训练过程中使用step记录功能
"""

import numpy as np
from game_bot.env.match3_env import MatchThreeEnv

def example_training_with_records():
    """示例：带记录的训练过程"""
    
    # 创建环境
    env = MatchThreeEnv(
        instance_id=12,
        level=13,
        seed=0,
        # level_range=(1, 10)
    )
    
    # 重置环境
    obs, info = env.reset()
    print("环境已重置")
    
    # 模拟一些随机动作
    max_steps = 20
    for step in range(max_steps):
        # 随机选择动作
        action = env.action_space.sample()
        
        # 执行动作
        obs, reward, terminated, truncated, info = env.step(action)
        
        print(f"Step {step + 1}: 动作={action[0]}, Reward={reward:.4f}, 终止={terminated}")
        
        if terminated or truncated:
            print("游戏结束")
            break
    
    # 保存step记录
    record_path = env.save_step_records()
    print(f"Step记录已保存到: {record_path}")
    
    # 获取摘要信息
    summary = env.get_step_summary()
    print("\n训练摘要:")
    print(f"总步数: {summary['total_steps']}")
    print(f"总Reward: {summary['total_reward']:.4f}")
    print(f"平均Reward: {summary['average_reward']:.4f}")
    print(f"操作分布: {summary['operation_distribution']}")
    print(f"最终游戏状态: {summary['final_game_status']}")
    
    # 关闭环境
    env.close()

def example_visualization():
    """示例：可视化step记录"""
    from visualize_step_records import StepRecordVisualizer
    
    # 假设已经有一个记录文件
    record_file = "./step_records/round_0_steps.json"
    
    try:
        visualizer = StepRecordVisualizer(record_file)
        
        # 打印摘要
        visualizer.print_summary()
        
        # 生成可视化图表
        print("\n生成可视化图表...")
        visualizer.plot_reward_trend()
        visualizer.plot_operation_distribution()
        visualizer.plot_action_heatmap()
        visualizer.plot_game_status_timeline()
        
    except FileNotFoundError:
        print(f"记录文件 {record_file} 不存在，请先运行训练示例")

if __name__ == "__main__":
    print("=" * 50)
    print("Step记录功能使用示例")
    print("=" * 50)
    
    # 运行训练示例
    print("\n1. 运行训练示例...")
    example_training_with_records()
    
    # 运行可视化示例
    print("\n2. 运行可视化示例...")
    example_visualization()
    
    print("\n示例完成！")
    print("\n使用方法:")
    print("1. 在训练过程中，环境会自动记录每个step的信息")
    print("2. 使用 env.save_step_records() 保存记录到JSON文件")
    print("3. 使用 env.get_step_summary() 获取摘要信息")
    print("4. 使用 visualize_step_records.py 进行可视化分析") 