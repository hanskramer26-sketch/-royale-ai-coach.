import unittest
import random
from tactical import TacticalArena, CARDS

class TacticalTests(unittest.TestCase):
    def test_cycle(self):
        env = TacticalArena()
        card = env.cycle[0][0]
        env.step([(card,0,1),None])
        self.assertEqual(env.cycle[0][-1],card)
        self.assertEqual(env.elixir[0],6-CARDS[card][0])

    def test_illegal(self):
        env = TacticalArena()
        with self.assertRaises(ValueError):
            env.step([("unknown",0,1),None])
        self.assertEqual(env.tick,0)

    def test_movement(self):
        env = TacticalArena()
        env.cycle[0].remove("Hog")
        env.cycle[0].insert(0,"Hog")
        env.step([("Hog",0,1),None])
        self.assertEqual(env.units[0].pos,3)

    def test_match(self):
        def run():
            rng = random.Random(123)
            env = TacticalArena(123)
            for _ in range(90):
                _,done,winner = env.step([rng.choice(env.legal(i)) for i in range(2)])
                self.assertTrue(all(0<=e<=10 for e in env.elixir))
                if done:
                    with self.assertRaises(ValueError):
                        env.step([None,None])
                    return env.tick,winner,env.towers
            self.fail("Match did not finish")
        self.assertEqual(run(),run())

if __name__ == "__main__":
    unittest.main()
