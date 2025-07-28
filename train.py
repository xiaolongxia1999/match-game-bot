import gymnasium as gym
import numpy as np
import torch.nn as nn
from game_bot import env
from sb3_contrib.common.maskable.policies import MaskableActorCriticPolicy, MaskableMultiInputActorCriticPolicy
from sb3_contrib.common.wrappers import ActionMasker
from sb3_contrib.ppo_mask import MaskablePPO
from stable_baselines3 import PPO
from game_bot.env.match3_env import MatchThreeEnv
from game_bot.networks.feature_extractor import EmbeddingLayerExtractor
from stable_baselines3.common.logger import configure
from stable_baselines3.common.vec_env import DummyVecEnv


tmp_path = "./sb3_log/exp_level-1000"
# set up logger
new_logger = configure(tmp_path, ["stdout", "csv", "tensorboard"])

def mask_fn(env: gym.Env) -> np.ndarray:
    # Do whatever you'd like in this function to return the action mask
    # for the current env. In this example, we assume the env has a
    # helpful method we can rely on.
    try:
        return env.valid_action_mask()
    except Exception as e:
        return env.unwrapped.valid_action_mask()

def make_env(rank):
    def _init():
        env = gym.make("Match3-v0", 
                       instance_id=222 + rank, 
                    #    level=40, 
                       save_step_records_path='',
                    #    save_step_records_path=f"./step_records/env_{rank}",
                       seed=0,
                       level_range=[1, 1000],
                       max_episode_steps=200
                       )
        env = ActionMasker(env, mask_fn)  # Wrap to enable masking
        return env
    return _init

# 创建多个环境
num_envs = 10
env = DummyVecEnv([make_env(i) for i in range(num_envs)])

policy_kwargs = dict(
                    features_extractor_class=EmbeddingLayerExtractor,
                    activation_fn=nn.ReLU,
                    net_arch=[dict(pi=[128, 128, 64], vf=[128, 128, 64])]
                    )

model = MaskablePPO(MaskableMultiInputActorCriticPolicy, env, 
            n_steps = 2048, 
            batch_size = 64,
            n_epochs = 10,
            # lr_schedule = 0.0001,
            policy_kwargs=policy_kwargs, 
            verbose=2)
            
model.set_logger(new_logger)
model.learn(total_timesteps=100_0000, progress_bar=True)
model.save("m3_ppo_model")

# # 训练完成后进行快速评估
# print("\n" + "="*50)
# print("训练完成，开始评估模型性能...")
# print("="*50)

# try:
#     from quick_evaluate import quick_evaluate
#     results = quick_evaluate("m3_ppo_model", num_episodes=5)
#     if results:
#         print("\n评估完成！模型已保存为 m3_ppo_model")
#         print("提示：使用 python evaluate.py 进行更详细的评估")
# except Exception as e:
#     print(f"评估过程中出现错误: {e}")
#     print("模型已保存，可以手动运行 python quick_evaluate.py 进行评估")

