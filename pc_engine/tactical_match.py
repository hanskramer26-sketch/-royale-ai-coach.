"""Offline autonomous matches with a one-step lookahead baseline."""
import argparse
import copy
import json
import random
from pathlib import Path
from tactical import TacticalArena

def score(env, side):
    other=1-side
    return (sum(env.towers[side])-sum(env.towers[other])
            + .35*(env.elixir[side]-env.elixir[other])
            + .25*sum(u.hp*(1 if u.side==side else -1) for u in env.units))

def planner(env, side, rng):
    opponents=env.legal(1-side)
    samples=[None]+rng.sample(opponents,min(4,len(opponents)))
    best=float("-inf")
    choices=[]
    for action in env.legal(side):
        total=0
        for response in samples:
            sim=copy.deepcopy(env)
            actions=[None,None]
            actions[side]=action
            actions[1-side]=response
            _,done,winner=sim.step(actions)
            total+=score(sim,side)+(100*winner*(1 if side==0 else -1) if done else 0)
        if total>best:
            best=total
            choices=[action]
        elif total==best:
            choices.append(action)
    return rng.choice(choices)

def match(seed=42, left="planner", right="random", model=None):
    rng=random.Random(seed)
    env=TacticalArena(seed)
    frames=[]
    for _ in range(90):
        actions=[]
        for side,policy in enumerate((left,right)):
            if policy=="planner":
                action=planner(env,side,rng)
            elif policy=="random":
                action=rng.choice(env.legal(side))
            elif policy=="neural" and model is not None:
                from tactical_neural import choose,ACTIONS
                action=ACTIONS[choose(model,env,side,rng,0)]
            else:
                raise ValueError("Unknown policy or missing model")
            actions.append(action)
        _,done,winner=env.step(actions)
        frames.append({"tick":env.tick,"actions":actions,"elixir":env.elixir[:],
                       "towers":copy.deepcopy(env.towers),
                       "units":[vars(u).copy() for u in env.units]})
        if done:
            return {"seed":seed,"policies":[left,right],"winner":winner,"frames":frames}
    raise RuntimeError("Match did not terminate")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--left",choices=["planner","random","neural"],default="planner")
    p.add_argument("--right",choices=["planner","random","neural"],default="random")
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--output",default="tactical_replay.json")
    a=p.parse_args()
    model=None
    if "neural" in (a.left,a.right):
        import torch
        from tactical_neural import network,DEVICE
        model=network()
        model.load_state_dict(torch.load(Path(__file__).with_name("tactical_weights.pt"),map_location=DEVICE,weights_only=True))
        model.eval()
    result=match(a.seed,a.left,a.right,model)
    Path(a.output).write_text(json.dumps(result),encoding="utf-8")
    print("Winner:",result["winner"],"Ticks:",len(result["frames"]))
