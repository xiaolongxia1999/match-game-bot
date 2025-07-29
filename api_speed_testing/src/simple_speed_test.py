import requests
import json
import time

# 定义基础URL
BASE_URL = "http://172.20.41.246:32766/api/Algorithm"

def test_single_request():
    """测试单个请求的速度"""
    print("=== 单次API速度测试 ===\n")
    
    # 测试启动游戏
    print("1. 测试启动游戏API...")
    url = f"{BASE_URL}/LevelStartAsync"
    headers = {"Content-Type": "application/json"}
    payload = {
        "instanceId": 999,
        "level": 1,
        "randSeed": 42
    }
    
    start_time = time.time()
    try:
        response = requests.post(url, json=payload, headers=headers)
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # 转换为毫秒
        
        print(f"响应时间: {response_time:.2f} ms")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = json.loads(response.text)
            print(f"响应成功: {result.get('code', 'N/A')}")
        else:
            print(f"响应失败: {response.text}")
            
    except Exception as e:
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        print(f"请求异常: {e}")
        print(f"响应时间: {response_time:.2f} ms")

def test_multiple_requests(num_requests=10):
    """测试多个请求的速度"""
    print(f"\n=== 多次API速度测试 ({num_requests} 次) ===\n")
    
    url = f"{BASE_URL}/LevelStartAsync"
    headers = {"Content-Type": "application/json"}
    
    response_times = []
    success_count = 0
    
    for i in range(num_requests):
        payload = {
            "instanceId": 1000 + i,  # 使用不同的实例ID
            "level": 1,
            "randSeed": 42
        }
        
        start_time = time.time()
        try:
            response = requests.post(url, json=payload, headers=headers)
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            response_times.append(response_time)
            
            if response.status_code == 200:
                success_count += 1
                print(f"请求 {i+1}: {response_time:.2f} ms ✓")
            else:
                print(f"请求 {i+1}: {response_time:.2f} ms ✗ ({response.status_code})")
                
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            response_times.append(response_time)
            print(f"请求 {i+1}: {response_time:.2f} ms ✗ (异常: {e})")
    
    # 计算统计信息
    if response_times:
        avg_time = sum(response_times) / len(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        success_rate = (success_count / num_requests) * 100
        
        print(f"\n=== 测试结果 ===")
        print(f"总请求数: {num_requests}")
        print(f"成功请求数: {success_count}")
        print(f"成功率: {success_rate:.1f}%")
        print(f"平均响应时间: {avg_time:.2f} ms")
        print(f"最快响应时间: {min_time:.2f} ms")
        print(f"最慢响应时间: {max_time:.2f} ms")

if __name__ == "__main__":
    # 运行单次测试
    test_single_request()
    
    # 运行多次测试
    test_multiple_requests(100) 