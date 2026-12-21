"""Offline labeled dataset preparation. Split by recording, not adjacent frames."""
import argparse
import json
import math
from pathlib import Path
import cv2

ROOT=Path(__file__).parent
CARDS=json.loads((ROOT/"cards.json").read_text(encoding="utf-8"))["cards"]
def extract(video,root,recording,split,stride):
    if not recording.isascii() or not recording.replace("-","").replace("_","").isalnum():
        raise ValueError("Use a unique recording ID with letters, digits, hyphens or underscores")
    if stride<1:raise ValueError("Stride must be positive")
    root=Path(root)
    for part in ("train","val"):
        if list((root/"images"/part).glob(recording+"__*")):
            raise ValueError("Recording ID already exists; use a unique ID")
    images=root/"images"/split
    labels=root/"labels"/split
    images.mkdir(parents=True,exist_ok=True)
    labels.mkdir(parents=True,exist_ok=True)
    cap=cv2.VideoCapture(str(video))
    if not cap.isOpened():raise ValueError("Cannot open recording")
    i=n=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok:break
            if i%stride==0:
                if not cv2.imwrite(str(images/f"{recording}__{i:08d}.jpg"),frame):
                    raise OSError("Image write failed")
                n+=1
            i+=1
    finally:cap.release()
    print(f"Extracted {n} images. Label manually before training.")
def validate(root):
    root=Path(root).resolve()
    seen={}
    counts={}
    for split in ("train","val"):
        images=sorted((root/"images"/split).glob("*.jpg"))
        if not images:raise ValueError(f"No images in {split}")
        counts[split]=0
        for img in images:
            recording,sep,_=img.stem.partition("__")
            if not sep:raise ValueError(f"Missing recording ID: {img}")
            if seen.setdefault(recording,split)!=split:
                raise ValueError(f"Recording appears in both splits: {recording}")
            label=root/"labels"/split/(img.stem+".txt")
            if not label.is_file():raise ValueError(f"Missing reviewed label: {label}")
            for line in label.read_text().splitlines():
                parts=line.split()
                if len(parts)!=5:raise ValueError(f"Invalid label: {label}")
                cls=int(parts[0])
                x,y,w,h=map(float,parts[1:])
                if not 0<=cls<len(CARDS) or not all(math.isfinite(v) for v in (x,y,w,h)) or not (0<w<=1 and 0<h<=1 and w/2<=x<=1-w/2 and h/2<=y<=1-h/2):
                    raise ValueError(f"Invalid class or box: {label}")
                counts[split]+=1
        if not counts[split]:raise ValueError(f"No annotated objects in {split}")
    config={"path":str(root),"train":"images/train","val":"images/val","names":[c["name"] for c in CARDS]}
    # JSON is a valid YAML subset.
    (root/"data.yaml").write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding="utf-8")
    print(counts)
    return root/"data.yaml"
if __name__=="__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    e=sub.add_parser("extract")
    e.add_argument("video");e.add_argument("root");e.add_argument("recording")
    e.add_argument("--split",choices=["train","val"],required=True)
    e.add_argument("--stride",type=int,default=30)
    v=sub.add_parser("validate");v.add_argument("root")
    a=p.parse_args()
    if a.command=="extract":extract(a.video,a.root,a.recording,a.split,a.stride)
    else:validate(a.root)
