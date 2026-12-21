"""Independent experimental combat model; illustrative stats, not official game physics."""
from dataclasses import dataclass
import random

# cost, health, damage, movement per tick, range
CARDS = {"Hog": (4, 12, 4, 2, 1), "Knight": (3, 15, 3, 1, 1),
         "Tesla": (4, 12, 4, 0, 3), "Fireball": (4, 0, 6, 0, 0),
         "Skeletons": (1, 4, 2, 1, 1), "Ice Spirit": (1, 3, 2, 2, 1),
         "Log": (2, 0, 3, 0, 0), "Musketeer": (4, 8, 3, 1, 4)}
@dataclass
class Unit:
    side: int
    lane: int
    pos: int
    hp: int
    card: str

class TacticalArena:
    def __init__(self, seed=42):
        rng = random.Random(seed)
        self.cycle = [rng.sample(list(CARDS), 8) for _ in range(2)]
        self.elixir = [5, 5]
        self.towers = [[40, 40], [40, 40]]
        self.units = []
        self.tick = 0

    def legal(self, side):
        return [None] + [(c, lane, depth) for c in self.cycle[side][:4]
                         if CARDS[c][0] <= self.elixir[side]
                         for lane in range(2) for depth in (1, 4)]

    def step(self, actions):
        if self.tick >= 90 or any(min(t)<=0 for t in self.towers):
            raise ValueError("Match finished")
        if len(actions)!=2 or any(a not in self.legal(i) for i,a in enumerate(actions)):
            raise ValueError("Illegal action")
        old = [sum(t) for t in self.towers]
        spells = []
        for side, action in enumerate(actions):
            if action is None:
                continue
            c, lane, depth = action
            cost,hp,damage,_,_ = CARDS[c]
            self.elixir[side] -= cost
            self.cycle[side].remove(c)
            self.cycle[side].append(c)
            if hp:
                self.units.append(Unit(side,lane,depth if side==0 else 20-depth,hp,c))
            else:
                spells.append((side,lane,damage,10+depth if side==0 else 10-depth))
        for side,lane,damage,pos in spells:
            for u in self.units:
                if u.side!=side and u.lane==lane and abs(u.pos-pos)<=4:
                    u.hp -= damage
        self.units = [u for u in self.units if u.hp>0]
        hits = [0]*len(self.units)
        moves = []
        for i,u in enumerate(self.units):
            _,_,damage,speed,reach = CARDS[u.card]
            targets = [(abs(v.pos-u.pos),j) for j,v in enumerate(self.units)
                       if v.side!=u.side and v.lane==u.lane and abs(v.pos-u.pos)<=reach]
            enemy = 1-u.side
            distance = abs((20 if u.side==0 else 0)-u.pos)
            if targets and u.card!="Hog":
                hits[min(targets)[1]] += damage
                moves.append(u.pos)
            elif distance<=reach:
                self.towers[enemy][u.lane] = max(0,self.towers[enemy][u.lane]-damage)
                moves.append(u.pos)
            else:
                moves.append(max(0,min(20,u.pos+speed*(1 if u.side==0 else -1))))
            if distance<=4:
                hits[i] += 2
        for i,u in enumerate(self.units):
            u.hp -= hits[i]
            u.pos = moves[i]
        self.units = [u for u in self.units if u.hp>0]
        self.tick += 1
        self.elixir = [min(10,e+(2 if self.tick>=60 else 1)) for e in self.elixir]
        done = self.tick>=90 or any(min(t)<=0 for t in self.towers)
        a,b = [ (sum(x>0 for x in t),sum(t)) for t in self.towers ]
        winner = ((a>b)-(a<b)) if done else 0
        reward = old[1]-sum(self.towers[1])-old[0]+sum(self.towers[0])+10*winner
        return reward,done,winner
