import unittest
from selfplay import train, evaluate

class SelfPlayTests(unittest.TestCase):
    def test_evaluation(self):
        r = evaluate({}, episodes=10)
        self.assertEqual(r["wins"]+r["draws"]+r["losses"], 10)
        self.assertTrue(0 <= r["win_rate"] <= 1)

    def test_training(self):
        r = train(60)
        self.assertGreater(r["learned_entries"], 0)
        self.assertEqual(r["training_episodes"], 60)

    def test_reproducibility(self):
        self.assertEqual(train(5), train(5))

if __name__ == "__main__":
    unittest.main()
