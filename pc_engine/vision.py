"""Offline analysis of saved recordings. Requires custom trained YOLO weights."""
import argparse
import json
from pathlib import Path
import cv2
from ultralytics import YOLO
import torch

def analyze(video,weights,out,confidence=.5,stride=5):
    video,weights,out=map(Path,(video,weights,out))
    if not video.is_file() or not weights.is_file():
        raise FileNotFoundError("Video and custom model weights are required")
    if stride<1 or not 0<confidence<=1:
        raise ValueError("Invalid stride or confidence")
    out.mkdir(parents=True,exist_ok=True)
    model=YOLO(str(weights))
    cap=cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise ValueError("Cannot open recording")
    fps=cap.get(cv2.CAP_PROP_FPS) or 30
    device=0 if torch.cuda.is_available() else "cpu"
    count=0
    frames=0
    try:
        with (out/"detections.jsonl").open("w",encoding="utf-8") as log:
            while True:
                ok,frame=cap.read()
                if not ok:break
                index=frames
                frames+=1
                if index%stride:continue
                result=model.predict(frame,conf=confidence,device=device,verbose=False)[0]
                objects=[]
                if result.boxes is not None:
                    for box in result.boxes:
                        cls=int(box.cls.item())
                        objects.append({"label":result.names[cls],"confidence":float(box.conf.item()),"xyxy_normalized":box.xyxyn[0].tolist()})
                log.write(json.dumps({"frame":index,"seconds":index/fps,"objects":objects},ensure_ascii=False)+"\n")
                if not cv2.imwrite(str(out/f"frame_{index:07d}.jpg"),result.plot()):
                    raise OSError("Could not save annotated frame")
                count+=1
    finally:
        cap.release()
    print(f"Analyzed {count} frames using {device}")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--weights",required=True)
    p.add_argument("--out",default="vision_output")
    p.add_argument("--stride",type=int,default=5)
    p.add_argument("--confidence",type=float,default=.5)
    a=p.parse_args()
    analyze(a.video,a.weights,a.out,a.confidence,a.stride)
