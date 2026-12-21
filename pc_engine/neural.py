"""DQN for the standalone abstract arena, not connected to Clash Royale."""
import argparse
import random
from collections import deque
from pathlib import Path
import torch
from torch import nn
from arena import Arena, CARDS

NAMES=list(CARDS)
ACTIONS=[None]+[(c,lane) for c in NAMES for lane in range(2)]
DEVICE=torch.device("cuda" if torch.cuda.is_available() else "cpu")
CHECKPOINT=Path(__file__).with_name("neural_weights.pt")

def encode(env):
    p,o=env.players
    return [p.elixir/10,o.elixir/10,env.turn/60]+[x/30 for x in p.towers+o.towers]+[min(x,30)/30 for x in p.pressure+o.pressure]+[float(c==name) for c in p.cycle for name in NAMES]

def mask(env):
    legal=env.legal(0)
    return [a in legal for a in ACTIONS]

def network():
    return nn.Sequential(nn.Linear(75,128),nn.ReLU(),nn.Linear(128,128),nn.ReLU(),nn.Linear(128,len(ACTIONS))).to(DEVICE)

def choose(net,env,epsilon=0):
    allowed=mask(env)
    if random.random()<epsilon:
        return random.choice([i for i,v in enumerate(allowed) if v])
    with torch.no_grad():
        x=torch.tensor(encode(env),dtype=torch.float32,device=DEVICE)
        q=net(x).masked_fill(~torch.tensor(allowed,device=DEVICE),-torch.inf)
        return int(q.argmax().item())

def train(episodes):
    net,target=network(),network()
    if CHECKPOINT.exists():
        net.load_state_dict(torch.load(CHECKPOINT,map_location=DEVICE,weights_only=True))
    target.load_state_dict(net.state_dict())
    optimizer=torch.optim.Adam(net.parameters(),lr=.0005)
    replay=deque(maxlen=20000)
    steps=0
    wins=0
    for ep in range(episodes):
        env=Arena()
        while True:
            s=encode(env)
            a=choose(net,env,max(.05,.8*(1-ep/max(1,episodes))))
            reward,done,winner=env.step([ACTIONS[a],random.choice(env.legal(1))])
            replay.append((s,a,reward,encode(env),done,mask(env)))
            steps+=1
            if len(replay)>=64 and steps%4==0:
                x,act,r,y,d,m=zip(*random.sample(replay,64))
                tensor=lambda z,dtype:torch.tensor(z,dtype=dtype,device=DEVICE)
                pred=net(tensor(x,torch.float32)).gather(1,tensor(act,torch.long).unsqueeze(1)).squeeze(1)
                with torch.no_grad():
                    nxt=target(tensor(y,torch.float32)).masked_fill(~tensor(m,torch.bool),-torch.inf).max(1).values
                    goal=tensor(r,torch.float32)+.95*nxt*(1-tensor(d,torch.float32))
                loss=nn.functional.smooth_l1_loss(pred,goal)
                optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(),5)
                optimizer.step()
            if steps%250==0:
                target.load_state_dict(net.state_dict())
            if done:
                wins+=winner==1
                break
        if (ep+1)%50==0:
            print(f"{ep+1}/{episodes}: training wins {wins/(ep+1):.1%}",flush=True)
    torch.save(net.state_dict(),CHECKPOINT)
    print(f"Device: {DEVICE}; training wins: {wins}/{episodes}")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--episodes",type=int,default=500)
    args=parser.parse_args()
    if args.episodes<1:
        parser.error("episodes must be positive")
    train(args.episodes)
