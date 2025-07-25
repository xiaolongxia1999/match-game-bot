import gymnasium as gym
import numpy as np
from game_bot import env
from sb3_contrib.common.maskable.policies import MaskableActorCriticPolicy, MaskableMultiInputActorCriticPolicy
from sb3_contrib.common.wrappers import ActionMasker
from sb3_contrib.ppo_mask import MaskablePPO
from stable_baselines3 import PPO
from game_bot.env.match3_env import MatchThreeEnv
from game_bot.networks.feature_extractor import EmbeddingLayerExtractor
from stable_baselines3.common.logger import configure

tmp_path = "./sb3_log/exp_level-1-50"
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

env = gym.make("Match3-v0", 
               instance_id=222, 
               level=13, 
               save_step_records_path="./step_records",
            #    seed=0,
            #    level_range=[1, 50],
               max_episode_steps=100
               )
# print(dir(env.unwrapped))
# exit(-1)
# env = MatchThreeEnv(instance_id=222, level=1, seed=233)
env = ActionMasker(env, mask_fn)  # Wrap to enable masking

policy_kwargs = dict(
    features_extractor_class=EmbeddingLayerExtractor,
    # features_extractor_kwargs=dict(features_dim=1),
)

# model = PPO("MultiInputPolicy", env, 
#             n_steps = 100, 
#             batch_size = 16,
#             n_epochs = 10,
#             policy_kwargs=policy_kwargs, verbose=2)

model = MaskablePPO(MaskableMultiInputActorCriticPolicy, env, 
            n_steps = 1024, 
            batch_size = 64,
            n_epochs = 10,
            policy_kwargs=policy_kwargs, 
            verbose=2)
            
model.set_logger(new_logger)
model.learn(total_timesteps=100_000, progress_bar=True)
model.save("m3_ppo_model")

