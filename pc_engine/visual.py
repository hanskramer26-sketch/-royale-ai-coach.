"""Visualizes the local simulator only."""
import tkinter as tk
import random
from arena import Arena, CARDS
from neural import network, choose, ACTIONS, CHECKPOINT, DEVICE
import torch

root=tk.Tk()
root.title("ROYALE AI | Neural Arena")
canvas=tk.Canvas(root,width=440,height=600,bg="#14202c",highlightthickness=0)
canvas.pack()
net=network()
trained=CHECKPOINT.exists()
if trained:
    net.load_state_dict(torch.load(CHECKPOINT,map_location=DEVICE,weights_only=True))
net.eval()
env=Arena()
running=False
last=None
def draw():
    canvas.delete("all")
    canvas.create_rectangle(30,45,410,480,fill="#476b42",outline="")
    canvas.create_rectangle(30,250,410,270,fill="#4096ba",outline="")
    for x in (125,315):
        canvas.create_rectangle(x-22,245,x+22,275,fill="#bc9b70",outline="")
    for i,p in enumerate(env.players):
        y=400 if i==0 else 95
        color="#58a6ff" if i==0 else "#ef7474"
        for lane,x in enumerate((125,315)):
            canvas.create_rectangle(x-35,y-24,x+35,y+24,fill=color,outline="")
            canvas.create_text(x,y,text=f"HP {p.towers[lane]}",fill="#101522")
            canvas.create_text(x, y-42 if i==0 else y+42,text=f"Druck {p.pressure[lane]}",fill="white")
    p=env.players[0]
    for i,c in enumerate(p.cycle[:4]):
        x=60+i*105
        canvas.create_rectangle(x-49,505,x+49,550,fill="#263b50",outline="#789")
        canvas.create_text(x,527,text=f"{c} / {CARDS[c][0]}",fill="white")
    if last:
        c,lane=last
        x=(125,315)[lane]
        canvas.create_line(220,490,x,310,arrow=tk.LAST,width=4,fill="#8df5be")
        canvas.create_text(x,295,text=c,fill="white")
    canvas.create_text(220,20,text=f"Runde {env.turn} | Elixier {p.elixir} : {env.players[1].elixir}",fill="white")
    canvas.create_text(220,580,text=("Trainiertes Netz" if trained else "Zufallsdemo – zuerst trainieren")+" | "+str(DEVICE),fill="white")
def tick():
    global running,last
    if not running:return
    last=ACTIONS[choose(net,env)] if trained else random.choice(env.legal(0))
    _,done,winner=env.step([last,random.choice(env.legal(1))])
    draw()
    if done:
        running=False
        canvas.create_text(220,235,text={1:"Sieg",0:"Unentschieden",-1:"Niederlage"}[winner],fill="white",font=("Arial",20,"bold"))
    else:root.after(500,tick)
def start():
    global running,env,last
    if running:return
    env=Arena()
    last=None
    running=True
    tick()
def stop():
    global running
    running=False
tk.Button(root,text="Neues Duell",command=start).pack(side=tk.LEFT)
tk.Button(root,text="Stopp",command=stop).pack(side=tk.LEFT)
draw()
root.mainloop()
