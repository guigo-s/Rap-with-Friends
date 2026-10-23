import unittest
from rapfriends.feedback import judgement_style


class JudgementTests(unittest.TestCase):
    def test_judgements_have_distinct_colors_and_a_rise_and_fall(self):
        colors = {judgement_style(label, 0)[0] for label in ("PERFEITO", "BOA", "QUASE", "CONTINUA!")}
        self.assertEqual(len(colors), 4)
        self.assertLess(judgement_style("BOA", 0.25)[1], judgement_style("BOA", 0)[1])
        self.assertGreater(judgement_style("BOA", 0.54)[1], judgement_style("BOA", 0.25)[1])
