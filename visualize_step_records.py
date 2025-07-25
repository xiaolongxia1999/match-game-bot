#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step记录可视化工具
用于分析和可视化env的step记录数据
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import argparse

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class StepRecordVisualizer:
    def __init__(self, record_file):
        """
        初始化可视化器
        :param record_file: step记录文件路径
        """
        self.record_file = record_file
        self.records = self.load_records()
        
    def load_records(self):
        """加载记录文件"""
        with open(self.record_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def plot_reward_trend(self, save_path=None):
        """绘制reward趋势图"""
        steps = [record['step'] for record in self.records]
        rewards = [record['reward'] for record in self.records]
        cumulative_rewards = np.cumsum(rewards)
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # 单步reward
        ax1.plot(steps, rewards, 'b-', alpha=0.7, linewidth=1)
        ax1.set_title('单步Reward趋势')
        ax1.set_xlabel('Step')
        ax1.set_ylabel('Reward')
        ax1.grid(True, alpha=0.3)
        
        # 累积reward
        ax2.plot(steps, cumulative_rewards, 'r-', linewidth=2)
        ax2.set_title('累积Reward趋势')
        ax2.set_xlabel('Step')
        ax2.set_ylabel('累积Reward')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_operation_distribution(self, save_path=None):
        """绘制操作类型分布"""
        operation_counts = {}
        for record in self.records:
            op_name = record['action']['operation_name']
            operation_counts[op_name] = operation_counts.get(op_name, 0) + 1
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        
        # 饼图
        labels = list(operation_counts.keys())
        sizes = list(operation_counts.values())
        colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
        
        ax1.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors)
        ax1.set_title('操作类型分布')
        
        # 柱状图
        ax2.bar(labels, sizes, color=colors)
        ax2.set_title('操作类型统计')
        ax2.set_xlabel('操作类型')
        ax2.set_ylabel('次数')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_action_heatmap(self, save_path=None):
        """绘制动作位置热力图"""
        # 创建11x9的网格
        action_grid = np.zeros((11, 9))
        
        for record in self.records:
            row = record['action']['row']
            col = record['action']['col']
            action_grid[row, col] += 1

        # 转为整数类型，避免fmt='d'报错
        action_grid = action_grid.astype(int)

        plt.figure(figsize=(10, 8))
        sns.heatmap(action_grid, annot=True, fmt='d', cmap='YlOrRd', 
                   xticklabels=range(9), yticklabels=range(11))
        plt.title('动作位置分布热力图')
        plt.xlabel('列')
        plt.ylabel('行')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_game_status_timeline(self, save_path=None):
        """绘制游戏状态时间线"""
        steps = [record['step'] for record in self.records]
        game_statuses = [record.get('game_status', 'unknown') for record in self.records]
        left_steps = [record.get('left_steps', 0) for record in self.records]
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # 游戏状态
        ax1.plot(steps, game_statuses, 'go-', markersize=6)
        ax1.set_title('游戏状态变化')
        ax1.set_xlabel('Step')
        ax1.set_ylabel('游戏状态')
        ax1.grid(True, alpha=0.3)
        
        # 剩余步数
        ax2.plot(steps, left_steps, 'mo-', markersize=6)
        ax2.set_title('剩余步数变化')
        ax2.set_xlabel('Step')
        ax2.set_ylabel('剩余步数')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
    
    def print_summary(self):
        """打印摘要信息"""
        # self.records = self.records[1:]

        total_steps = len(self.records)
        total_reward = sum(record['reward'] for record in self.records)
        avg_reward = total_reward / total_steps if total_steps > 0 else 0
        
        print("=" * 50)
        print("STEP记录摘要")
        print("=" * 50)
        print(f"总步数: {total_steps}")
        print(f"总Reward: {total_reward:.4f}")
        print(f"平均Reward: {avg_reward:.4f}")
        print(f"最终游戏状态: {self.records[-1].get('game_status', 'unknown')}")
        
        # 操作类型统计
        operation_counts = {}
        for record in self.records:
            op_name = record['action']['operation_name']
            operation_counts[op_name] = operation_counts.get(op_name, 0) + 1
        
        print("\n操作类型分布:")
        for op_name, count in operation_counts.items():
            percentage = (count / total_steps) * 100
            print(f"  {op_name}: {count}次 ({percentage:.1f}%)")
        
        # 位置统计
        position_counts = {}
        for record in self.records:
            pos = f"({record['action']['row']}, {record['action']['col']})"
            position_counts[pos] = position_counts.get(pos, 0) + 1
        
        print(f"\n最常操作的位置 (前5个):")
        sorted_positions = sorted(position_counts.items(), key=lambda x: x[1], reverse=True)
        for pos, count in sorted_positions[:5]:
            print(f"  {pos}: {count}次")
    
    def export_detailed_report(self, output_path):
        """导出详细报告"""
        report = {
            'summary': {
                'total_steps': len(self.records),
                'total_reward': sum(record['reward'] for record in self.records),
                'average_reward': sum(record['reward'] for record in self.records) / len(self.records) if self.records else 0,
                'final_game_status': self.records[-1].get('game_status', 'unknown') if self.records else 'unknown'
            },
            'step_details': self.records
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"详细报告已保存到: {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Step记录可视化工具')
    parser.add_argument('record_file', help='step记录文件路径')
    parser.add_argument('--output_dir', default='./visualization_output', help='输出目录')
    parser.add_argument('--all', action='store_true', help='生成所有可视化图表')
    
    args = parser.parse_args()
    
    # 创建输出目录
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    
    # 初始化可视化器
    visualizer = StepRecordVisualizer(args.record_file)
    
    # 打印摘要
    visualizer.print_summary()
    
    if args.all:
        # 生成所有图表
        visualizer.plot_reward_trend(f"{args.output_dir}/reward_trend.png")
        visualizer.plot_operation_distribution(f"{args.output_dir}/operation_distribution.png")
        visualizer.plot_action_heatmap(f"{args.output_dir}/action_heatmap.png")
        visualizer.plot_game_status_timeline(f"{args.output_dir}/game_status_timeline.png")
        visualizer.export_detailed_report(f"{args.output_dir}/detailed_report.json")
        print(f"\n所有图表已保存到: {args.output_dir}")
    else:
        # 交互式显示
        print("\n选择要显示的图表:")
        print("1. Reward趋势图")
        print("2. 操作类型分布")
        print("3. 动作位置热力图")
        print("4. 游戏状态时间线")
        print("5. 导出详细报告")
        
        choice = input("请输入选择 (1-5): ").strip()
        
        if choice == '1':
            visualizer.plot_reward_trend()
        elif choice == '2':
            visualizer.plot_operation_distribution()
        elif choice == '3':
            visualizer.plot_action_heatmap()
        elif choice == '4':
            visualizer.plot_game_status_timeline()
        elif choice == '5':
            visualizer.export_detailed_report(f"{args.output_dir}/detailed_report.json")

if __name__ == "__main__":
    main() 