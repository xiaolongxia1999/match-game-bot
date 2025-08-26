import os
import numpy as np
import torch.nn as nn
import gymnasium as gym
from loguru import logger

from sb3_contrib.ppo_mask import MaskablePPO
from sb3_contrib.common.wrappers import ActionMasker
from sb3_contrib.common.maskable.policies import MaskableMultiInputActorCriticPolicy
from sb3_contrib.common.maskable.utils import get_action_masks
from stable_baselines3.common.evaluation import evaluate_policy

from game_bot import env
from game_bot.networks.feature_extractor import EmbeddingLayerExtractor

# 日志设置
logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO")
# logger.add(lambda msg: print(msg, end=""), level="DEBUG")

def mask_fn(env: gym.Env) -> np.ndarray:
    # Do whatever you'd like in this function to return the action mask
    # for the current env. In this example, we assume the env has a
    # helpful method we can rely on.
    try:
        return env.valid_action_mask()
    except Exception:
        return env.unwrapped.valid_action_mask()

def evaluate_model(model, env, level_start, level_end):
    """
    评估模型在指定关卡区间的表现
    """
    rewards = []
    win_cnt = 0
    round_cnt = 0
    win_level = []
    faile_level = []
    long_step_level = []

    for level in range(level_start, level_end):
        obs, _ = env.reset(options={"level": level, "save_records": False})
        total_reward = 0
        while True:
            action_masks = get_action_masks(env)
            action, _ = model.predict(obs, action_masks=action_masks, deterministic=False)
            obs, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            if terminated or truncated:
                game_status = info.get("game_status", -1)
                rewards.append(total_reward)
                round_cnt += 1
                logger.info(f"game_status: {game_status}")
                logger.info(f"level: {level}, win_cnt: {win_cnt}, round_cnt: {round_cnt}, 当前关卡消耗的步数：{info['step']}, 总通关率: {win_cnt / round_cnt}")
                if info['step'] > 50:
                    long_step_level.append(level)
                if int(game_status) == 3:
                    win_cnt += 1
                    win_level.append(level)
                else:
                    faile_level.append(level)
                break
    logger.info(f"通关关卡: {win_level}")
    logger.info(f"失败关卡: {faile_level}")
    logger.info(f"超长步数关卡: {long_step_level}")
    print("done!")
    return np.mean(rewards), np.std(rewards)

if __name__ == "__main__":
    rank = 0

    # 创建环境
    env = gym.make(
        "Match3-v0",
        instance_id=222 + rank,
        level=1,
        save_step_records_path=f"./evaluate_step_records/env_{rank}",
        seed=0,
        max_episode_steps=50  # 降低到50步，足够覆盖50步的游戏
    )
    env = ActionMasker(env, mask_fn)  # 包装以支持动作掩码

    # 模型参数
    weight_path = "/Users/yalla/Documents/match-3/模型/1-1000-level/m3_ppo_model_1000w-step.zip"
    # model = MaskablePPO.load(weight_path)


    num_envs = 16  # 增加并行环境数量
    n_steps = 512  # 减少每个环境的步数，512步约等于10局游戏
    policy_kwargs = dict(
        features_extractor_class=EmbeddingLayerExtractor,
        activation_fn=nn.ReLU,
        net_arch=dict(pi=[256, 256, 128], vf=[256, 256, 128])  # 更深的网络
    )

    # 初始化模型
    model = MaskablePPO(
        MaskableMultiInputActorCriticPolicy,
        env,
        n_steps=n_steps,
        batch_size=128,
        n_epochs=10,
        learning_rate=3e-4,
        policy_kwargs=policy_kwargs,
        verbose=2
    )

    # 加载权重
    model.load(weight_path)

    # 评估模型
    evaluate_model(model, env, 1200, 1300)

    # # 评估模型（默认运行10个episode）
    # mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10, deterministic=True)
    # print(f"平均回报: {mean_reward:.2f} ± {std_reward:.2f}")

