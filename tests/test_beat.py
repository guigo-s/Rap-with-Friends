import unittest
from rapfriends.beat import metronome_motion


class MetronomeTests(unittest.TestCase):
    def test_downbeats_share_pulse_and_alternate_direction(self):
        first, left = metronome_motion(0)
        second, right = metronome_motion(1)
        self.assertEqual(first, second)
        self.assertAlmostEqual(left, -right)
        self.assertLess(metronome_motion(0.5)[0], first)
