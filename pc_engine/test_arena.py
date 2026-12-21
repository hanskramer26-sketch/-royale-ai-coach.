import unittest
from arena import Arena, train

class ArenaTests(unittest.TestCase):
    def test_initial_hand(self):
        env=Arena(1)
        self.assertEqual(len(env.players[0].cycle),8)
        self.assertEqual(len(set(env.players[0].cycle)),8)
    def test_cycle_and_cost(self):
        env=Arena(1)
        card=env.players[0].cycle[0]
        env.step([(card,0),None])
        self.assertEqual(env.players[0].cycle[-1],card)
        self.assertLessEqual(env.players[0].elixir,10)
    def test_illegal(self):
        env=Arena(1)
        with self.assertRaises(ValueError):
            env.step([("unknown",0),None])
    def test_terminal(self):
        env=Arena(1)
        for _ in range(60):
            _,done,_=env.step([None,None])
        self.assertTrue(done)
    def test_training(self):
        result=train(10)
        self.assertEqual(result["episodes"],10)
        self.assertGreater(result["learned_state_actions"],0)

if __name__=="__main__":
    unittest.main()
