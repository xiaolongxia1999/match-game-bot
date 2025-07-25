from gymnasium.envs.registration import register

from game_bot.env.match3_env import MatchThreeEnv
# Example for the CartPole environment
register(
    # unique identifier for the env `name-version`
    id="Match3-v0",
    # path to the class for creating the env
    # Note: entry_point also accept a class as input (and not only a string)
    entry_point="game_bot.env.match3_env:MatchThreeEnv",
    # Max number of steps per episode, using a `TimeLimitWrapper`
    max_episode_steps=500,
)
