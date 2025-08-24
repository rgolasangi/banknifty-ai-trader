from pathlib import Path
import numpy as np
import torch

class Policy:
    def __init__(self, model_path: str = 'models/policy.pt'):
        self.path = Path(model_path)
        self.model = None
        if self.path.exists():
            try:
                self.model = torch.jit.load(self.path)
                self.model.eval()
            except Exception:
                self.model = None

    def act(self, features: np.ndarray) -> dict:
        if self.model is None:
            return {'structure': 'Hold', 'delta_target': 0.0, 'tenor': 'near', 'stop_mult': 1.0, 'probs': [1,0,0,0,0]}
        with torch.no_grad():
            x = torch.from_numpy(features.astype(np.float32))
            out = self.model(x)
            out = out.detach().cpu().numpy().astype(np.float32)
        logits = out[:5]
        probs = np.exp(logits - logits.max()); probs = probs / (probs.sum() + 1e-8)
        struct_idx = int(probs.argmax())
        structure_map = ['Hold', 'LongCall', 'LongPut', 'BullCallSpread', 'BearPutSpread']
        delta_target = float(np.clip(out[5], -1, 1))
        tenor_bucket = float(np.clip(out[6], -1, 1))
        stop_mult = float(np.interp(np.clip(out[7], -1, 1), [-1,1], [0.5, 2.0]))
        tenor = 'near' if tenor_bucket < -0.33 else ('next' if tenor_bucket < 0.33 else 'far')
        return {'structure': structure_map[struct_idx], 'delta_target': delta_target, 'tenor': tenor, 'stop_mult': stop_mult, 'probs': probs.tolist()}
