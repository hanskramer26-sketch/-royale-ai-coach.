"""Visualize recorded TacticalArena matches only. No live game capture or control."""
import argparse
import json
from pathlib import Path
import tkinter as tk

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("replay", nargs="?", default="tactical_replay.json")
    args = parser.parse_args()
    data = json.loads(Path(args.replay).read_text(encoding="utf-8"))
    frames = data["frames"]
    if not frames:
        parser.error("Replay contains no frames")
    root = tk.Tk()
    root.title("ROYALE AI | Offline Tactical Replay")
    root.configure(bg="#101522")
    status = tk.Label(root, bg="#101522", fg="white", font=("Arial", 12))
    status.pack(pady=8)
    canvas = tk.Canvas(root,width=360,height=530,bg="#163e39",highlightthickness=0)
    canvas.pack()
    controls = tk.Frame(root,bg="#101522")
    controls.pack(fill="x",pady=8)
    index = tk.IntVar(value=0)
    playing = False
    colors = ("#4db8ff","#ff7777")
    def coords(lane,pos):
        return 95+170*lane, 475-21*pos
    def draw(*_):
        f = frames[index.get()]
        canvas.delete("all")
        canvas.create_rectangle(0,250,360,280,fill="#245b82",outline="")
        for lane in (0,1):
            x,_=coords(lane,0)
            canvas.create_rectangle(x-24,250,x+24,280,fill="#a99b73",outline="")
            for side in (0,1):
                _,y=coords(lane,20*side)
                canvas.create_rectangle(x-30,y-20,x+30,y+20,fill=colors[side],outline="")
                canvas.create_text(x,y,text=str(f["towers"][side][lane]),fill="#101522",font=("Arial",13,"bold"))
        for side,a in enumerate(f["actions"]):
            if a is None:
                continue
            card,lane,depth=a
            pos=depth if side==0 else 20-depth
            if card in ("Fireball","Log"):
                pos=10+depth if side==0 else 10-depth
            x,y=coords(lane,pos)
            canvas.create_oval(x-18,y-18,x+18,y+18,outline=colors[side],width=3)
            canvas.create_text(x+36,y,text=card,fill="white",anchor="w")
        for u in f["units"]:
            x,y=coords(u["lane"],u["pos"])
            x+=-12 if u["side"]==0 else 12
            canvas.create_oval(x-10,y-10,x+10,y+10,fill=colors[u["side"]],outline="#102030")
            canvas.create_text(x,y,text=str(u["hp"]),fill="#101522",font=("Arial",8,"bold"))
            canvas.create_text(x,y-17,text=u["card"],fill="white",font=("Arial",8))
        status.config(text=f'Tick {f["tick"]}/{len(frames)} | Elixir {f["elixir"][0]} : {f["elixir"][1]}')
    def toggle():
        nonlocal playing
        playing=not playing
        btn.config(text="Pause" if playing else "Play")
    def advance():
        nonlocal playing
        if playing:
            if index.get()<len(frames)-1:
                index.set(index.get()+1)
                draw()
            else:
                playing=False
                btn.config(text="Play")
        root.after(350,advance)
    btn=tk.Button(controls,text="Play",command=toggle)
    btn.pack(side="left",padx=8)
    tk.Button(controls,text="Restart",command=lambda:(index.set(0),draw())).pack(side="left")
    tk.Scale(root,from_=0,to=len(frames)-1,orient="horizontal",variable=index,
             command=draw,length=340,bg="#101522",fg="white",highlightthickness=0).pack()
    winner={1:"Blue",0:"Draw",-1:"Red"}[data["winner"]]
    tk.Label(root,text=f'{data["policies"][0]} vs {data["policies"][1]} | Winner: {winner}',
             bg="#101522",fg="white").pack(pady=6)
    draw()
    root.after(350,advance)
    root.mainloop()

if __name__ == "__main__":
    main()
