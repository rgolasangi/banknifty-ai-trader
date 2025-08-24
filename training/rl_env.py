import gymnasium as gym
import numpy as np

class BankNiftyEnv(gym.Env):
    metadata = {'render_modes': ['human']}
    def __init__(self, series_len: int = 20000, seed: int = 42):
        super().__init__()
        self.rng = np.random.default_rng(seed)
        self.returns = self.rng.normal(0, 0.0009, size=series_len).astype(np.float32)
        self.idx = 10
        self.position = 0.0
        self.pnl = 0.0
        self.observation_space = gym.spaces.Box(low=-5, high=5, shape=(8,), dtype=np.float32)
        self.action_space = gym.spaces.Box(low=-1, high=1, shape=(4,), dtype=np.float32)

    def _features(self):
        w = self.returns[self.idx-10:self.idx]
        ret = float(w.mean()); vol = float(w.std()+1e-6)
        z = (w - ret) / vol
        skew = float(np.mean(z**3)); kurt = float(np.mean(z**4))
        ttx = 1.0 - self.idx/len(self.returns)
        return np.array([ret, vol, skew, kurt, ttx, self.position, self.pnl/1000.0, 1.0], dtype=np.float32)

    def reset(self, seed=None, options=None):
        self.idx = 10
        self.position = 0.0
        self.pnl = 0.0
        return self._features(), {}

    def step(self, action):
        direction = float(np.tanh(action[0]))
        intensity = float(np.clip((action[1]+1)/2, 0, 1))
        r = float(self.returns[self.idx])
        trade_pnl = direction * intensity * r * 1000.0
        self.pnl += trade_pnl
        self.position = direction * intensity
        self.idx += 1
        obs = self._features()
        terminated = self.idx >= len(self.returns)
        reward = trade_pnl - abs(intensity)*0.02
        return obs, float(reward), bool(terminated), False, {}
