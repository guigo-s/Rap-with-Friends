import unittest
from rapfriends.controls import rebind, validate_bindings


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.defaults = [[1, 2], [3, 4], [5, 6], [7, 8]]

    def test_conflicting_key_swaps_without_disabling_a_lane(self):
        keys = [row[:] for row in self.defaults]
        self.assertTrue(rebind(keys, 0, 0, 7, {99}))
        self.assertEqual(keys[0], [7, 2])
        self.assertEqual(keys[3], [1, 8])
        self.assertEqual(len({key for row in keys for key in row}), 8)

    def test_reserved_and_corrupt_saved_controls_fall_back_safely(self):
        for value in (None, [], [[1, 2]] * 4, [[True, 2], [3, 4], [5, 6], [7, 8]], [[99, 2], [3, 4], [5, 6], [7, 8]]):
            self.assertEqual(validate_bindings(value, self.defaults, {99}), self.defaults)
        self.assertFalse(rebind(self.defaults, 0, 0, 99, {99}))
        self.assertEqual(self.defaults[0], [1, 2])
