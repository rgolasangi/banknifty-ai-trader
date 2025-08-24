import os
import torch
import torch.nn as nn

class SmallPolicy(nn.Module):
    def __init__(self, inp=8, hid=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(inp, hid), nn.Tanh(),
            nn.Linear(hid, hid), nn.Tanh(),
            nn.Linear(hid, 8)
        )
    def forward(self, x):
        if x.dim()==1: x = x.unsqueeze(0)
        return self.net(x).squeeze(0)

os.makedirs('models', exist_ok=True)
m = SmallPolicy()
example = torch.randn(8)
ts = torch.jit.trace(m, example)
ts.save('models/policy.pt')
print('Saved TorchScript model to training/models/policy.pt')
