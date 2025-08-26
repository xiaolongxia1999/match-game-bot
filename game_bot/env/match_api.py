import requests
import json
import time

import os

# 定义基础URL，从环境变量获取，若未设置则使用默认值
BASE_URL = os.environ.get("MATCH_API_BASE_URL", "http://172.28.164.242:9002/api/Algorithm")
    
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
    if str(response.status_code) != "200": # 这是服务的状态
        raise ValueError(f"[error] response: {response}！" )

    response_dict = json.loads(response.text)
    if response_dict['code'] != 200: # 这是游戏的状态
        raise ValueError(f"{response.text}, \n请检查输入：{payload}！" )


    return response_dict

def game_operation(instance_id=0, row=0, col=0, operation_type=0):
    """发送游戏操作指令
    
    operation_type 格子操作每局:一个默认状态=-1,单击=0,左=1,右=2,上=3,下=4,道具1=5,
                                道具2=6,道具3=7,道具4=8,续关道具=9,跳过结算流程=10,开始结算流程=11
    
    """
    url = f"{BASE_URL}/OperationInputAsync"
    headers = {"Content-Type": "application/json"}
    payload = {
        "instanceId": instance_id,
        "row": row,
        "col": col,
        "operationType": operation_type
    }

    max_retries = 1
    for attempt in range(max_retries):
        response = requests.post(url, json=payload, headers=headers)
        try:
            response_dict = json.loads(response.text)
            break  # 成功解析，跳出循环
        except json.JSONDecodeError as e:
            print(f"[JSONDecodeError] 第{attempt+1}次尝试，response.text内容无法解析为JSON: {response.text[:30]}, 请求为：{payload}")
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                raise ValueError(f"服务端返回内容不是合法JSON，内容为: {response.text}") from e

    if str(response.status_code) != "200": # 这是服务的状态
        raise ValueError(f"[error] response: {response}！" )
    
    if response_dict['code'] != 200: # 这是游戏的状态
        raise ValueError(f"{response.text}, \n请检查输入：{payload}！" )

    return response_dict

def reset_game(instance_id=0):
    """重置游戏实例"""
    url = f"{BASE_URL}/LevelDeleteAsync"
    headers = {"Content-Type": "application/json"}
    payload = {"instanceId": instance_id}
    
    response = requests.post(url, json=payload, headers=headers)
    if str(response.status_code) != "200": # 这是服务的状态
        raise ValueError(f"[error] response: {response}！" )
    
    response_dict = json.loads(response.text)
    if response_dict['code'] != 200: # 这是游戏的状态
        raise ValueError(f"{response.text}, \n请检查输入：{payload}！" )

    return response_dict
