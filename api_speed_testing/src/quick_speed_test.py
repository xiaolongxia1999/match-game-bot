import requests
import json
import time
import statistics
from typing import List, Dict

# 定义基础URL
BASE_URL = "http://172.20.41.246:32766/api/Algorithm"

def start_game(instance_id=0, level=0, rand_seed=0):
    """启动游戏"""
    url = f"{BASE_URL}/LevelStartAsync"
    headers = {"Content-Type": "application/json"}
    payload = {
        "instanceId": instance_id,
        "level": level,
        "randSeed": rand_seed
    }
    
    response = requests.post(url, json=payload, headers=headers)
    return json.loads(response.text)

def game_operation(instance_id=0, row=0, col=0, operation_type=0):
    """发送游戏操作指令"""
    url = f"{BASE_URL}/OperationInputAsync"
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

def reset_game(instance_id=0):
    """重置游戏实例"""
    url = f"{BASE_URL}/LevelDeleteAsync"
    headers = {"Content-Type": "application/json"}
    payload = {"instanceId": instance_id}
    
    response = requests.post(url, json=payload, headers=headers)
    return json.loads(response.text)

def test_api_speed(func, num_requests=10, *args, **kwargs):
    """测试API响应速度"""
    response_times = []
    success_count = 0
    
    print(f"开始测试 {func.__name__}，共 {num_requests} 个请求...")
    
    for i in range(num_requests):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            response_times.append(response_time)
            success_count += 1
            
            if (i + 1) % 5 == 0:
                print(f"  已完成 {i + 1}/{num_requests} 个请求")
                
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            response_times.append(response_time)
            print(f"  请求 {i + 1} 失败: {e}")
    
    # 计算统计信息
    if response_times:
        avg_time = statistics.mean(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        success_rate = (success_count / num_requests) * 100
        
        print(f"\n=== {func.__name__} 测试结果 ===")
        print(f"请求数量: {num_requests}")
        print(f"成功数量: {success_count}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"平均响应时间: {avg_time:.2f} ms")
        print(f"最小响应时间: {min_time:.2f} ms")
        print(f"最大响应时间: {max_time:.2f} ms")
        
        if len(response_times) > 1:
            std_dev = statistics.stdev(response_times)
            print(f"标准差: {std_dev:.2f} ms")
        
        return {
            "function": func.__name__,
            "total_requests": num_requests,
            "success_count": success_count,
            "success_rate": success_rate,
            "avg_time": avg_time,
            "min_time": min_time,
            "max_time": max_time,
            "response_times": response_times
        }
    
    return None

def run_quick_test():
    """运行快速测试"""
    print("=== API速度快速测试 ===\n")
    
    results = []
    
    # 测试1: 启动游戏
    print("1. 测试启动游戏API...")
    result1 = test_api_speed(start_game, 20, instance_id=500, level=1, rand_seed=42)
    if result1:
        results.append(result1)
    
    # 测试2: 游戏操作
    print("\n2. 测试游戏操作API...")
    # 先启动一个游戏
    try:
        start_game(instance_id=501, level=1, rand_seed=42)
        result2 = test_api_speed(game_operation, 20, instance_id=501, row=2, col=3, operation_type=2)
        if result2:
            results.append(result2)
    except Exception as e:
        print(f"游戏操作测试失败: {e}")
    
    # 测试3: 重置游戏
    print("\n3. 测试重置游戏API...")
    result3 = test_api_speed(reset_game, 20, instance_id=502)
    if result3:
        results.append(result3)
    
    # 打印总结
    print("\n=== 测试总结 ===")
    for result in results:
        print(f"{result['function']}: 平均 {result['avg_time']:.2f}ms, 成功率 {result['success_rate']:.1f}%")
    
    # 保存结果
    with open('quick_speed_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\n测试完成！结果已保存到 quick_speed_test_results.json")

if __name__ == "__main__":
    run_quick_test() 