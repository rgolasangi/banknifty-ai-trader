
# Cloud-only workflow

You said your laptop is slow. Use these cloud steps:

## Training & Export (Google Colab + Drive)
1. Upload `banknifty-ai-trader.zip` to Google Drive.
2. Open `cloud/colab_training.ipynb` in Colab.
3. Run all cells: it will export `training/models/policy.pt` and copy into `trading-app/models/`.
4. Optionally run full PPO training (`train.py`) if you have time, then `export_torchscript.py`.

## Push to GitHub (from Colab)
- In the notebook, provide your GitHub PAT (repo scope), choose repo name, and push.
- No local machine required.

## Deploy on Render (Free tier)
- Create a Web Service from your GitHub repo.
- Use Docker build; service root should be `/trading-app` (or set context to `trading-app`).
- Set env vars:
  - `TRADING_MODE=PAPER`
  - `ENV=prod`
  - `PORT=10000`
  - `ENABLE_WORKER=true`
- For LIVE later, add `Z_API_KEY`, `Z_API_SECRET`, `Z_ACCESS_TOKEN`.
- Health check: `/health`

## Notes
- Paper execution simulates slippage and latency.
- Worker builds strategies from the TorchScript model via `policy.py` + `strategy_builder.py`.
- Always start with PAPER, verify logs and orders table timings.
