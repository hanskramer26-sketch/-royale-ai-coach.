"""Standalone abstract two-lane simulator. No game connection."""
import random
from dataclasses import dataclass, field

CARDS = {
    "Hog": (4, 4, 0), "Knight": (3, 1, 3),
    "Tesla": (4, 0, 5), "Fireball": (4, 2, 3),
    "Skeletons": (1, 0, 2), "Ice Spirit": (1, 0, 1),
    "Log": (2, 1, 2), "Musketeer": (4, 2, 4),
}
@dataclass
class Player:
    elixir: int = 5
    towers: list = field(default_factory=lambda: [30, 30])
    cycle: list = field(default_factory=lambda: list(CARDS))
    pressure: list = field(default_factory=lambda: [0, 0])

class Arena:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.players = [Player(), Player()]
        for p in self.players:
            self.rng.shuffle(p.cycle)
        self.turn = 0

    def legal(self, side):
        p = self.players[side]
        return [None] + [(c, lane) for c in p.cycle[:4]
                         if CARDS[c][0] <= p.elixir for lane in range(2)]

    def state(self, side):
        p, o = self.players[side], self.players[1-side]
        return (p.elixir//3, o.elixir//3,
                tuple(p.cycle[:4]), tuple(min(3,x) for x in o.pressure),
                tuple((a>b)-(a<b) for a,b in zip(p.towers,o.towers)))

    def step(self, actions):
        if self.turn >= 60 or any(min(p.towers)<=0 for p in self.players):
            raise ValueError("Episode finished")
        if any(a not in self.legal(i) for i,a in enumerate(actions)):
            raise ValueError("Illegal action")
        old = [sum(p.towers) for p in self.players]
        defense = [[0,0],[0,0]]
        for i,a in enumerate(actions):
            p = self.players[i]
            if a is not None:
                c,lane = a
                cost,attack,block = CARDS[c]
                p.elixir -= cost
                p.cycle.remove(c)
                p.cycle.append(c)
                p.pressure[lane] += attack
                defense[i][lane] = block
        for i,p in enumerate(self.players):
            o = self.players[1-i]
            for lane in range(2):
                damage = max(0,o.pressure[lane]-defense[i][lane])
                p.towers[lane] = max(0,p.towers[lane]-damage)
            p.elixir = min(10,p.elixir+(2 if self.turn>=40 else 1))
        for p in self.players:
            p.pressure = [max(0,x-2) for x in p.pressure]
        self.turn += 1
        done = self.turn>=60 or any(min(p.towers)<=0 for p in self.players)
        def value(p): return (sum(x>0 for x in p.towers),sum(p.towers))
        a,b = map(value,self.players)
        winner = (a>b)-(a<b) if done else 0
        reward = (old[1]-sum(self.players[1].towers))-(old[0]-sum(self.players[0].towers))+10*winner
        return reward,done,winner

def train(episodes=1000, seed=42):
    rng=random.Random(seed)
    q={}
    wins=0
    for _ in range(episodes):
        env=Arena(rng.randrange(2**32))
        while True:
            s=env.state(0)
            legal=env.legal(0)
            a=rng.choice(legal) if rng.random()<.2 else max(legal,key=lambda x:q.get((s,x),0))
            reward,done,winner=env.step([a,rng.choice(env.legal(1))])
            future=0 if done else max(q.get((env.state(0),x),0) for x in env.legal(0))
            q[s,a]=q.get((s,a),0)+.15*(reward+.95*future-q.get((s,a),0))
            if done:
                wins+=winner==1
                break
    return {"episodes":episodes,"training_wins":wins,"learned_state_actions":len(q)}

if __name__=="__main__":
    print(train())
