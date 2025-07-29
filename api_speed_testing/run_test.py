#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
速度测试启动脚本
"""

import os
import sys

def main():
    """主函数"""
    # 添加src目录到Python路径
    src_dir = os.path.join(os.path.dirname(__file__), 'src')
    sys.path.insert(0, src_dir)
    
    # 切换到src目录
    os.chdir(src_dir)
    
    print("="*60)
    print("API速度测试工具")
    print("="*60)
    print("选择测试模式:")
    print("1. 主测试程序 (使用配置文件)")
    print("2. 原始测试程序")
    print("3. 简单测试")
    print("4. 快速测试")
    print("="*60)
    
    try:
        choice = input("请输入选择 (1-4): ").strip()
        
        if choice == "1":
            print("运行主测试程序...")
            from main_speed_test import main as run_main_test
            run_main_test()
        elif choice == "2":
            print("运行原始测试程序...")
            from speed_test import main as run_speed_test
            run_speed_test()
        elif choice == "3":
            print("运行简单测试...")
            from simple_speed_test import main as run_simple_test
            run_simple_test()
        elif choice == "4":
            print("运行快速测试...")
            from quick_speed_test import main as run_quick_test
            run_quick_test()
        else:
            print("无效选择，使用默认的主测试程序...")
            from main_speed_test import main as run_main_test
            run_main_test()
            
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    except Exception as e:
        print(f"运行测试时发生错误: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main()) 