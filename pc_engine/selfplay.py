"""Tabular self-play in the abstract arena, with independent evaluation."""
import argparse
import json
import random
from pathlib import Path
from arena import Arena

def choose(env, side, q, rng, epsilon=0):
    legal = env.legal(side)
    if rng.random() < epsilon:
        return rng.choice(legal)
    state = env.state(side)
    scores = [q.get((state, a), 0.0) for a in legal]
    return rng.choice([a for a, v in zip(legal, scores) if v == max(scores)])

def evaluate(q, episodes=200, seed=991):
    rng = random.Random(seed)
    wins = draws = 0
    for i in range(episodes):
        env = Arena(rng.randrange(2**32))
        side = i % 2
        while True:
            actions = [rng.choice(env.legal(j)) for j in range(2)]
            actions[side] = choose(env, side, q, rng)
            _, done, winner = env.step(actions)
            if done:
                wins += winner == (1 if side == 0 else -1)
                draws += winner == 0
                break
    return {"episodes": episodes, "wins": wins, "draws": draws,
            "losses": episodes-wins-draws, "win_rate": wins/episodes}

def train(episodes=2000, seed=42):
    rng = random.Random(seed)
    q = {}
    baseline = evaluate(q)
    opponent = {}
    for ep in range(episodes):
        env = Arena(rng.randrange(2**32))
        side = ep % 2
        epsilon = max(.08, .6*(1-ep/episodes))
        while True:
            state = env.state(side)
            action = choose(env, side, q, rng, epsilon)
            actions = [None, None]
            actions[side] = action
            actions[1-side] = choose(env, 1-side, opponent, rng, .15)
            reward, done, _ = env.step(actions)
            if side == 1:
                reward = -reward
            future = 0 if done else max(q.get((env.state(side), a), 0) for a in env.legal(side))
            old = q.get((state, action), 0)
            q[state, action] = old + .15*(reward + .95*future-old)
            if done:
                break
        if (ep+1)%50 == 0:
            opponent = q.copy()
    return {"training_episodes": episodes, "learned_entries": len(q),
            "baseline": baseline, "evaluation": evaluate(q),
            "scope": "Abstract simulator; evaluation against random opponent only"}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=2000)
    p.add_argument("--output", default="selfplay_report.json")
    a = p.parse_args()
    if a.episodes < 1:
        p.error("episodes must be positive")
    report = train(a.episodes)
    Path(a.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
