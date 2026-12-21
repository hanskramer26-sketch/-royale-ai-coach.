"""Train an offline detector from reviewed labeled recordings."""
import argparse
from pathlib import Path
import shutil
import torch
from ultralytics import YOLO
from dataset import validate

def train(root,epochs,base):
    if epochs<1:raise ValueError("Epochs must be positive")
    config=validate(root)
    device=0 if torch.cuda.is_available() else "cpu"
    model=YOLO(base)
    model.train(data=str(config),epochs=epochs,imgsz=640,batch=8,device=device,workers=0,project=str(Path(root).resolve()/"runs"),name="royale")
    best=Path(model.trainer.best)
    if not best.is_file():raise RuntimeError("Training did not produce best weights")
    output=Path(root).resolve()/"royale_custom.pt"
    shutil.copy2(best,output)
    metrics=YOLO(str(output)).val(data=str(config),device=device,workers=0)
    print("Validation mAP50:",metrics.box.map50)
    print("Validation mAP50-95:",metrics.box.map)
    print("Saved:",output)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root")
    p.add_argument("--epochs",type=int,default=50)
    p.add_argument("--base",default="yolo11n.pt")
    a=p.parse_args()
    train(a.root,a.epochs,a.base)
