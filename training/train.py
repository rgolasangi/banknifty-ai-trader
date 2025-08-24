from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from rl_env import BankNiftyEnv

def make_env():
    return BankNiftyEnv(series_len=30000)

env = DummyVecEnv([make_env])
model = PPO('MlpPolicy', env, verbose=1, tensorboard_log='./tb')
model.learn(total_timesteps=400_000)
model.save('models/ppo_banknifty')
print('Saved to models/ppo_banknifty.zip')
