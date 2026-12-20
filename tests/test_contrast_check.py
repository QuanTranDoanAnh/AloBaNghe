"""Tests for tools/contrast_check.py.

Ground truth comes from the WCAG 2.1 definition, independent of the implementation:
black-on-white is exactly 21:1, identical colours are exactly 1:1.
"""
import unittest

from tools.contrast_check import PAIRS, TOKENS, luminance, ratio


class ContrastMathTest(unittest.TestCase):
    def test_known_wcag_anchors(self):
        self.assertAlmostEqual(ratio("#000000", "#FFFFFF"), 21.0, places=2)
        self.assertAlmostEqual(ratio("#FFFFFF", "#000000"), 21.0, places=2)
        self.assertAlmostEqual(ratio("#777777", "#777777"), 1.0, places=6)

    def test_ratio_is_symmetric(self):
        self.assertAlmostEqual(ratio("#10243D", "#EAF2FF"), ratio("#EAF2FF", "#10243D"), places=9)

    def test_luminance_bounds_and_order(self):
        self.assertAlmostEqual(luminance("#000000"), 0.0, places=9)
        self.assertAlmostEqual(luminance("#FFFFFF"), 1.0, places=9)
        self.assertLess(luminance("#111827"), luminance("#EAF2FF"))

    def test_srgb_linearization_uses_the_low_channel_branch(self):
        # #050505 sits below the 0.03928 cutoff, so a naive gamma-only curve gets it wrong.
        self.assertAlmostEqual(luminance("#050505"), 0.0015176349, places=9)


class TokenCoverageTest(unittest.TestCase):
    def test_both_schemes_defined(self):
        self.assertEqual(set(TOKENS), {"light", "dark"})

    def test_every_pair_resolves_in_every_scheme(self):
        for scheme, tokens in TOKENS.items():
            for fg, bg, _, label in PAIRS:
                self.assertIn(fg, tokens, f"{fg} missing from {scheme} ({label})")
                self.assertIn(bg, tokens, f"{bg} missing from {scheme} ({label})")

    def test_transcript_pairs_demand_the_enhanced_target(self):
        # Spec 03 section 3.2: transcript text and labels are >=7:1, not the 4.5:1 minimum.
        transcript = {(fg, bg): m for fg, bg, m, _ in PAIRS
                      if fg in ("text.other", "text.owner", "text.primary")
                      and bg in ("surface.other", "surface.owner", "surface.base")
                      and bg != "surface.base"}
        self.assertTrue(transcript)
        for (fg, bg), minimum in transcript.items():
            self.assertGreaterEqual(minimum, 7.0, f"{fg} on {bg} must require >=7:1")

    def test_shipped_tokens_meet_their_targets(self):
        for scheme, tokens in TOKENS.items():
            for fg, bg, minimum, label in PAIRS:
                r = ratio(tokens[fg], tokens[bg])
                self.assertGreaterEqual(
                    r, minimum, f"{scheme}: {fg} on {bg} = {r:.2f}:1, needs {minimum}:1 ({label})")


if __name__ == "__main__":
    unittest.main()
