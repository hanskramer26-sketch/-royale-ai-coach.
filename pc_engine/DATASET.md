# Card recognition dataset
The initial catalog has 62 reference cards. Costs, names and tags are provisional and not verified against the current game patch. IDs are stable; append new classes rather than reorder. Evolutions and other visual variants are not separately modeled yet.
Use recordings you have permission to process. Keep private recordings and generated weights local, not in the public repository.
From pc_engine, with the vision dependencies installed:
```powershell
.\.venv\Scripts\python.exe dataset.py extract match1.mp4 data match1 --split train
.\.venv\Scripts\python.exe dataset.py extract match2.mp4 data match2 --split val
```
Manually annotate each visible target using a YOLO-compatible labeling tool. For consistency label deployed troop/building instances, not hand icons; spells without persistent visual instances may need separate event labels in a later model. Save matching .txt files under labels/train and labels/val. Each line is class_id center_x center_y width height (normalized). A reviewed negative image gets an empty file. Never reuse the same recording in both splits.
```powershell
.\.venv\Scripts\python.exe dataset.py validate data
.\.venv\Scripts\python.exe train_vision.py data --epochs 50
.\.venv\Scripts\python.exe vision.py match3.mp4 --weights data/royale_custom.pt
```
Use multiple independent recordings, varied arenas and visual conditions. Evaluate on additional unseen matches before claiming recognition accuracy. No labeled images or trained weights are supplied.
