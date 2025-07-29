import requests
import json
import time
import statistics
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Tuple

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

# 定义基础URL
BASE_URL = "http://172.20.41.246:32766/api/Algorithm"

class APISpeedTester:
    """API速度测试器"""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.results = []
        
    def start_game(self, instance_id: int = 0, level: int = 0, rand_seed: int = 0) -> Dict:
        """启动游戏"""
        url = f"{self.base_url}/LevelStartAsync"
        headers = {"Content-Type": "application/json"}
        payload = {
            "instanceId": instance_id,
            "level": level,
            "randSeed": rand_seed
        }
        
        response = requests.post(url, json=payload, headers=headers)
        return json.loads(response.text)

    def game_operation(self, instance_id: int = 0, row: int = 0, col: int = 0, operation_type: int = 0) -> Dict:
        """发送游戏操作指令"""
        url = f"{self.base_url}/OperationInputAsync"
        headers = {"Content-Type": "application/json"}
        payload = {
            "instanceId": instance_id,
            "row": row,
            "col": col,
            "operationType": operation_type
        }

        response = requests.post(url, json=payload, headers=headers)
        if response.status_code != 200:
            raise ValueError(f"[error] {response.text}, 请检查输入：{payload}")
        
        return json.loads(response.text)

    def reset_game(self, instance_id: int = 0) -> Dict:
        """重置游戏实例"""
        url = f"{self.base_url}/LevelDeleteAsync"
        headers = {"Content-Type": "application/json"}
        payload = {"instanceId": instance_id}
        
        response = requests.post(url, json=payload, headers=headers)
        return json.loads(response.text)

    def test_single_request(self, func, *args, **kwargs) -> Tuple[float, Dict]:
        """测试单个请求的速度"""
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            return response_time, result
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            return response_time, {"error": str(e)}

    def test_batch_requests(self, func, num_requests: int = 100, *args, **kwargs) -> List[float]:
        """批量测试请求速度"""
        response_times = []
        
        print(f"开始批量测试 {num_requests} 个请求...")
        
        for i in range(num_requests):
            response_time, result = self.test_single_request(func, *args, **kwargs)
            response_times.append(response_time)
            
            if (i + 1) % 10 == 0:
                print(f"已完成 {i + 1}/{num_requests} 个请求")
        
        return response_times

    def test_concurrent_requests(self, func, num_requests: int = 50, max_workers: int = 10, *args, **kwargs) -> List[float]:
        """并发测试请求速度"""
        response_times = []
        
        print(f"开始并发测试 {num_requests} 个请求，最大并发数: {max_workers}...")
        
        def make_request():
            return self.test_single_request(func, *args, **kwargs)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(make_request) for _ in range(num_requests)]
            
            for i, future in enumerate(as_completed(futures)):
                response_time, result = future.result()
                response_times.append(response_time)
                
                if (i + 1) % 10 == 0:
                    print(f"已完成 {i + 1}/{num_requests} 个并发请求")
        
        return response_times

    def analyze_performance(self, response_times: List[float], test_name: str = "测试") -> Dict:
        """分析性能数据"""
        if not response_times:
            return {}
        
        analysis = {
            "测试名称": test_name,
            "请求数量": len(response_times),
            "平均响应时间(ms)": statistics.mean(response_times),
            "中位数响应时间(ms)": statistics.median(response_times),
            "最小响应时间(ms)": min(response_times),
            "最大响应时间(ms)": max(response_times),
            "标准差(ms)": statistics.stdev(response_times) if len(response_times) > 1 else 0,
            "95%分位数(ms)": np.percentile(response_times, 95),
            "99%分位数(ms)": np.percentile(response_times, 99),
            "成功率(%)": (len([r for r in response_times if r > 0]) / len(response_times)) * 100
        }
        
        return analysis

    def print_analysis(self, analysis: Dict):
        """打印分析结果"""
        print("\n" + "="*50)
        print(f"性能分析结果: {analysis['测试名称']}")
        print("="*50)
        for key, value in analysis.items():
            if key != "测试名称":
                if isinstance(value, float):
                    print(f"{key}: {value:.2f}")
                else:
                    print(f"{key}: {value}")
        print("="*50)

    def plot_performance(self, response_times: List[float], test_name: str = "测试", save_dir: str = "results"):
        """绘制性能图表"""
        import os
        
        plt.figure(figsize=(15, 10))
        
        # 响应时间分布直方图
        plt.subplot(2, 2, 1)
        plt.hist(response_times, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        plt.title(f'{test_name} - 响应时间分布')
        plt.xlabel('响应时间 (ms)')
        plt.ylabel('频次')
        plt.grid(True, alpha=0.3)
        
        # 响应时间趋势图
        plt.subplot(2, 2, 2)
        plt.plot(response_times, alpha=0.7, color='red')
        plt.title(f'{test_name} - 响应时间趋势')
        plt.xlabel('请求序号')
        plt.ylabel('响应时间 (ms)')
        plt.grid(True, alpha=0.3)
        
        # 累积分布函数
        plt.subplot(2, 2, 3)
        sorted_times = sorted(response_times)
        cumulative = np.arange(1, len(sorted_times) + 1) / len(sorted_times)
        plt.plot(sorted_times, cumulative, color='green')
        plt.title(f'{test_name} - 累积分布函数')
        plt.xlabel('响应时间 (ms)')
        plt.ylabel('累积概率')
        plt.grid(True, alpha=0.3)
        
        # 箱线图
        plt.subplot(2, 2, 4)
        plt.boxplot(response_times, patch_artist=True, boxprops=dict(facecolor='lightblue'))
        plt.title(f'{test_name} - 响应时间箱线图')
        plt.ylabel('响应时间 (ms)')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # 确保保存目录存在
        os.makedirs(save_dir, exist_ok=True)
        
        # 保存图表到指定目录
        save_path = os.path.join(save_dir, f'{test_name}_performance.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"图表已保存到: {save_path}")
        
        # plt.show()

    def run_comprehensive_test(self):
        """运行综合测试"""
        print("开始综合API速度测试...")
        
        # 测试1: 启动游戏
        print("\n1. 测试启动游戏API...")
        start_times = self.test_batch_requests(self.start_game, 50, instance_id=100, level=1, rand_seed=42)
        start_analysis = self.analyze_performance(start_times, "启动游戏")
        self.print_analysis(start_analysis)
        
        # 测试2: 游戏操作
        print("\n2. 测试游戏操作API...")
        # 先启动一个游戏
        self.start_game(instance_id=101, level=1, rand_seed=42)
        operation_times = self.test_batch_requests(self.game_operation, 50, instance_id=101, row=2, col=3, operation_type=2)
        operation_analysis = self.analyze_performance(operation_times, "游戏操作")
        self.print_analysis(operation_analysis)
        
        # 测试3: 重置游戏
        print("\n3. 测试重置游戏API...")
        reset_times = self.test_batch_requests(self.reset_game, 50, instance_id=102)
        reset_analysis = self.analyze_performance(reset_times, "重置游戏")
        self.print_analysis(reset_analysis)
        
        # 测试4: 并发测试
        print("\n4. 测试并发请求...")
        concurrent_times = self.test_concurrent_requests(self.start_game, 100, 10, instance_id=200, level=1, rand_seed=42)
        concurrent_analysis = self.analyze_performance(concurrent_times, "并发启动游戏")
        self.print_analysis(concurrent_analysis)
        
        # 绘制图表
        self.plot_performance(start_times, "启动游戏")
        self.plot_performance(operation_times, "游戏操作")
        self.plot_performance(reset_times, "重置游戏")
        self.plot_performance(concurrent_times, "并发启动游戏")
        
        return {
            "启动游戏": start_analysis,
            "游戏操作": operation_analysis,
            "重置游戏": reset_analysis,
            "并发启动游戏": concurrent_analysis
        }

def main():
    """主函数"""
    tester = APISpeedTester()
    
    # 运行综合测试
    results = tester.run_comprehensive_test()
    
    # 保存结果到文件
    with open('speed_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\n测试完成！结果已保存到 speed_test_results.json")

if __name__ == "__main__":
    main() 