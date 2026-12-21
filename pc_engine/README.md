# Royale AI Neural Engine

Standalone experimental simulator; no connection to the real game.
Requires Python 3.10+ and PyTorch 2.4+. Tkinter is included in typical Windows Python installations.

From the pc_engine folder:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch
.\.venv\Scripts\python.exe -m unittest test_arena
.\.venv\Scripts\python.exe neural.py --episodes 500
.\.venv\Scripts\python.exe visual.py
```
For RTX GPU acceleration select a CUDA-compatible PyTorch wheel using https://pytorch.org/get-started/locally/ and install a compatible NVIDIA driver. Check CUDA availability with:
```powershell
.\.venv\Scripts\python.exe -c "import torch; print(torch.cuda.is_available())"
```
The network uses CPU when CUDA is unavailable. Training saves neural_weights.pt locally. Only load trusted checkpoints. Training win rate is against a random opponent, not a real-world performance estimate. Visual arrows indicate abstract lanes, not exact game tiles. Without a checkpoint the visualizer uses random actions. No iPhone connection yet.
