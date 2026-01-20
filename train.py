import os
import random
import json

import gymnasium as gym
import numpy as np
import torch.nn as nn
from game_bot import env

from sb3_contrib.common.maskable.policies import MaskableActorCriticPolicy, MaskableMultiInputActorCriticPolicy
from sb3_contrib.common.wrappers import ActionMasker
from sb3_contrib.ppo_mask import MaskablePPO
from stable_baselines3 import PPO
from game_bot.env.match3_env import MatchThreeEnv
from game_bot.networks.cnn_feature_extractor import CNNFeatureExtractor
from stable_baselines3.common.logger import configure
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
from loguru import logger

tmp_path = "./sb3_log/exp_level-1000"
# set up logger
new_logger = configure(tmp_path, ["stdout", "csv", "tensorboard"])

# 设置loguru日志文件保存到本地
logger.add(os.path.join(tmp_path, "train.log"), rotation="10 MB", retention="10 days", encoding="utf-8", enqueue=True)


def mask_fn(env: gym.Env) -> np.ndarray:
    # Do whatever you'd like in this function to return the action mask
    # for the current env. In this example, we assume the env has a
    # helpful method we can rely on.
    try:
        return env.valid_action_mask()
    except Exception as e:
        return env.unwrapped.valid_action_mask()

def make_env(rank, level_list):
    logger.info(f"创建环境: {rank}")
    def _init():
        env = gym.make("Match3-v0", 
                    instance_id = rank, 
                    level_list = level_list,
                    #    level=40, 
                    save_step_records_path='',
                    #    save_step_records_path=f"./step_records/env_{rank}",
                    seed=0,
                    max_episode_steps=50  # 降低到100步，足够覆盖50步的游戏
                    )
        env = ActionMasker(env, mask_fn)  # Wrap to enable masking
        return env
    return _init


def random_split_level(save_dir = "./level_splits"):
    
    # 设置随机种子保证可复现
    random.seed(42)

    if os.path.exists(os.path.join(save_dir, "train_levels.json")):
        logger.info(f"读取已有的关卡分割")
        with open(os.path.join(save_dir, "test_levels.json"), "r", encoding="utf-8") as f:
            test_levels = json.load(f)
        with open(os.path.join(save_dir, "val_levels.json"), "r", encoding="utf-8") as f:
            val_levels = json.load(f)
        with open(os.path.join(save_dir, "train_levels.json"), "r", encoding="utf-8") as f:
            train_levels = json.load(f)
    else:    
        logger.info(f"生成新的关卡分割")
        all_levels = list(range(1, 50))
        random.shuffle(all_levels)

        # 分配数量
        num_test = 2
        num_val = 1
        num_train = 7

        # 计算每组的数量
        total = num_test + num_val + num_train
        group_size = len(all_levels) // total

        test_levels = all_levels[:group_size * num_test]
        val_levels = all_levels[group_size * num_test: group_size * (num_test + num_val)]
        train_levels = all_levels[group_size * (num_test + num_val): group_size * (num_test + num_val + num_train)]

        # 如果有剩余，分配到训练集
        remain = all_levels[group_size * total:]
        train_levels += remain

        # 保存到本地
        os.makedirs(save_dir, exist_ok=True)

        with open(os.path.join(save_dir, "test_levels.json"), "w", encoding="utf-8") as f:
            json.dump(test_levels, f, ensure_ascii=False, indent=2)
        with open(os.path.join(save_dir, "val_levels.json"), "w", encoding="utf-8") as f:
            json.dump(val_levels, f, ensure_ascii=False, indent=2)
        with open(os.path.join(save_dir, "train_levels.json"), "w", encoding="utf-8") as f:
            json.dump(train_levels, f, ensure_ascii=False, indent=2)
        print(f"关卡分割已保存到 {save_dir}")
    
    print(f"测试集关卡数: {len(test_levels)}")
    print(f"验证集关卡数: {len(val_levels)}")
    print(f"训练集关卡数: {len(train_levels)}")

    return train_levels, val_levels, test_levels


if __name__ == "__main__":
    save_dir = "weights"
    if not os.path.exists(save_dir):
        os.makedirs(save_dir, exist_ok=True)

    train_levels, val_levels, test_levels = random_split_level()
    # exit(-1)
    # 创建多个环境
    num_envs = 16  # 增加并行环境数量
    n_steps = 512  # 减少每个环境的步数，512步约等于10局游戏
    env = DummyVecEnv([make_env(i, train_levels) for i in range(num_envs)])
    # 使用 VecNormalize 并启用奖励归一化
    env = VecNormalize(env, norm_obs=False, norm_reward=True, clip_obs=200., clip_reward=200.)

    # CNN 网络配置
    policy_kwargs = dict(
                        features_extractor_class=CNNFeatureExtractor,
                        features_extractor_kwargs=dict(features_dim=256),  # CNN输出维度
                        activation_fn=nn.ReLU,
                        net_arch=[dict(pi=[256, 128], 
                                       vf=[256, 128])]  # CNN已提取特征，网络可以浅一些
                        )

    model = MaskablePPO(MaskableMultiInputActorCriticPolicy, 
                env, 
                n_steps = n_steps, 
                batch_size = 256,  # CNN的BatchNorm层需要更大的batch size
                n_epochs = 10,
                learning_rate = 3e-4,  # CNN学习率
                gamma = 0.99,  # 折扣因子
                gae_lambda = 0.95,  # GAE参数
                clip_range = 0.2,  # PPO裁剪范围
                ent_coef = 0.01,  # 熵系数，鼓励探索
                policy_kwargs=policy_kwargs, 
                verbose=2)
                
    model.set_logger(new_logger)
    for i in range(100):
        save_path = os.path.join(save_dir, f"match3_ppo_model_{i}")
        model.learn(total_timesteps=10_0000, reset_num_timesteps=False, progress_bar=True, log_interval=10)
        model.save(save_path)

