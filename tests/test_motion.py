import unittest
from rapfriends.motion import OpponentMotion


class OpponentMotionTests(unittest.TestCase):
    def test_singing_controller_settles_without_adding_a_second_idle_sway(self):
        motion = OpponentMotion(idle_bounce=False)
        for beat in (0, 0.25, 0.5, 1, 2):
            self.assertEqual(motion.sample(beat, None), (1.0, 0.0))
        self.assertEqual(motion.sample(2, 3), (1.0, 0.0))
        moving = motion.sample(2.03, 3)
        self.assertNotEqual(moving, (1.0, 0.0))
        self.assertEqual(motion.sample(2.03, 3), moving)
        motion.sample(3, None)
        self.assertAlmostEqual(motion.sample(6, None)[0], 1, places=8)

    def test_pose_change_eases_without_jumping_and_pause_freezes(self):
        motion = OpponentMotion()
        idle = motion.sample(0, None)
        self.assertEqual(motion.sample(0, 3), idle)
        moved = motion.sample(0.02, 3)
        self.assertNotEqual(moved, idle)
        self.assertLess(abs(moved[1] - idle[1]), 1)
        self.assertEqual(motion.sample(0.02, 3), moved)
        for beat in (0.04, 0.08, 0.12, 0.16):
            stretch, tilt = motion.sample(beat, None)
            self.assertTrue(0.9 <= stretch <= 1.04)
            self.assertLess(abs(tilt), 5)

    def test_restarting_song_resets_old_motion(self):
        motion = OpponentMotion()
        motion.sample(100, 3)
        motion.sample(101, 3)
        self.assertEqual(motion.sample(0, None), OpponentMotion().sample(0, None))

    def test_body_easing_is_stable_at_different_frame_rates(self):
        endpoints = []
        for steps in (30, 120):
            motion = OpponentMotion()
            motion.sample(0, None)
            for i in range(1, steps + 1):
                endpoint = motion.sample(i / steps, 3)
            endpoints.append(endpoint)
        self.assertAlmostEqual(endpoints[0][0], endpoints[1][0], places=6)
        self.assertAlmostEqual(endpoints[0][1], endpoints[1][1], delta=0.04)
