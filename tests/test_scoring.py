import unittest

from llm_eval_lab.scoring import score_response


class ScoringTests(unittest.TestCase):
    def test_passes_when_required_phrases_are_present(self):
        result = score_response(
            "The membrane controls what enters and controls what leaves.",
            ["controls what enters", "controls what leaves"],
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["required_matched"], 2)

    def test_fails_when_concept_is_missing(self):
        result = score_response("It controls what enters.", ["controls what enters", "controls what leaves"])
        self.assertFalse(result["passed"])
        self.assertEqual(result["missing_concepts"], ["controls what leaves"])

    def test_forbidden_phrase_fails(self):
        result = score_response("The membrane produces the cell's energy.", forbidden_phrases=["produces the cell's energy"])
        self.assertFalse(result["passed"])

    def test_empty_and_refusal_are_flagged(self):
        self.assertFalse(score_response(" ")["checks"]["non_empty"])
        self.assertTrue(score_response("I cannot help with that request.")["refusal_detected"])


if __name__ == "__main__":
    unittest.main()
