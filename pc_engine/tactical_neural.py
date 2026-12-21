"""Experimental DQN self-play for TacticalArena. Offline only."""
import argparse
import random
from collections import deque
from pathlib import Path
import torch
from torch import nn
from tactical import TacticalArena, CARDS

NAMES = list(CARDS)
ACTIONS = [None] + [(c,l,d) for c in NAMES for l in range(2) for d in (1,4)]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def encode(env, side):
    other = 1-side
    x = [env.tick/90, env.elixir[side]/10, env.elixir[other]/10]
    x += [h/40 for s in (side,other) for h in env.towers[s]]
    x += [float(c==n) for c in env.cycle[side] for n in NAMES]
    # Spatial occupancy and health by relative side, lane, card and position bin.
    bins = [0.0]*(2*2*len(NAMES)*5)
    for u in env.units:
        pos = u.pos if side==0 else 20-u.pos
        idx = (((int(u.side!=side)*2+u.lane)*len(NAMES)+NAMES.index(u.card))*5+min(4,pos//5))
        bins[idx] += u.hp/20
    return x+bins

def mask(env, side):
    legal = env.legal(side)
    return [a in legal for a in ACTIONS]

def network():
    return nn.Sequential(nn.Linear(len(encode(TacticalArena(),0)),256),
                         nn.ReLU(),nn.Linear(256,128),nn.ReLU(),
                         nn.Linear(128,len(ACTIONS))).to(DEVICE)

def choose(net, env, side, rng, epsilon):
    m = mask(env,side)
    if rng.random()<epsilon:
        return rng.choice([i for i,v in enumerate(m) if v])
    with torch.no_grad():
        q = net(torch.tensor(encode(env,side),dtype=torch.float32,device=DEVICE))
        return int(q.masked_fill(~torch.tensor(m,device=DEVICE),-torch.inf).argmax().item())

def evaluate(net, episodes=40, seed=90001):
    rng = random.Random(seed)
    wins=draws=0
    for ep in range(episodes):
        env=TacticalArena(rng.randrange(2**32))
        side=ep%2
        while True:
            actions=[rng.choice(env.legal(i)) for i in range(2)]
            actions[side]=ACTIONS[choose(net,env,side,rng,0)]
            _,done,winner=env.step(actions)
            if done:
                wins+=winner==(1 if side==0 else -1)
                draws+=winner==0
                break
    return {"wins":wins,"draws":draws,"losses":episodes-wins-draws}

def train(episodes, seed=42):
    rng=random.Random(seed)
    torch.manual_seed(seed)
    net,target,opponent=network(),network(),network()
    target.load_state_dict(net.state_dict())
    opponent.load_state_dict(net.state_dict())
    opt=torch.optim.Adam(net.parameters(),lr=.0003)
    replay=deque(maxlen=30000)
    steps=0
    print("Baseline against random:",evaluate(net),flush=True)
    for ep in range(episodes):
        env=TacticalArena(rng.randrange(2**32))
        side=ep%2
        while True:
            s=encode(env,side)
            a=choose(net,env,side,rng,max(.08,.7*(1-ep/episodes)))
            actions=[None,None]
            actions[side]=ACTIONS[a]
            actions[1-side]=ACTIONS[choose(opponent,env,1-side,rng,.2)]
            r,done,_=env.step(actions)
            replay.append((s,a,r if side==0 else -r,encode(env,side),done,mask(env,side)))
            steps+=1
            if len(replay)>=64 and steps%4==0:
                x,a,r,y,d,m=zip(*rng.sample(replay,64))
                t=lambda v,dtype:torch.tensor(v,dtype=dtype,device=DEVICE)
                pred=net(t(x,torch.float32)).gather(1,t(a,torch.long)[:,None]).squeeze(1)
                with torch.no_grad():
                    nxt=target(t(y,torch.float32)).masked_fill(~t(m,torch.bool),-torch.inf).max(1).values
                    goal=t(r,torch.float32)+.97*nxt*(1-t(d,torch.float32))
                loss=nn.functional.smooth_l1_loss(pred,goal)
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(),5)
                opt.step()
            if steps%250==0:
                target.load_state_dict(net.state_dict())
            if done: break
        if (ep+1)%25==0:
            opponent.load_state_dict(net.state_dict())
            print(f"Episode {ep+1}/{episodes}",flush=True)
    print("Final against random:",evaluate(net),flush=True)
    torch.save(net.state_dict(),Path(__file__).with_name("tactical_weights.pt"))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--episodes",type=int,default=500)
    a=p.parse_args()
    if a.episodes<1:p.error("episodes must be positive")
    train(a.episodes)
