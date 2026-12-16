import unittest
from plonk_kzg.fiat_shamir_sponge import absorb_transcript_frames, COSET_GENERATOR_OMEGA, QUOTIENT_LIN_WITNESS

class TestPlonkKzg(unittest.TestCase):
    def test_absorb_transcript_frames_boundary(self):
        # Should not raise when len(frame) == frame_ceiling (VEC-14-EXACT-CEILING-BOUNDARY)
        frame_ceiling = 32
        frames = [b"a" * 32]
        try:
            absorb_transcript_frames(frames, frame_ceiling)
        except ValueError:
            self.fail("absorb_transcript_frames raised ValueError on exact ceiling boundary")

    def test_absorb_transcript_frames_below_ceiling(self):
        # Should not raise when len(frame) < frame_ceiling
        frame_ceiling = 32
        frames = [b"a" * 31]
        try:
            absorb_transcript_frames(frames, frame_ceiling)
        except ValueError:
            self.fail("absorb_transcript_frames raised ValueError on length below ceiling")

    def test_absorb_transcript_frames_above_ceiling(self):
        # Should raise when len(frame) > frame_ceiling
        frame_ceiling = 32
        frames = [b"a" * 33]
        with self.assertRaises(ValueError) as cm:
            absorb_transcript_frames(frames, frame_ceiling)
        self.assertEqual(str(cm.exception), "VEC-14-EXACT-CEILING-BOUNDARY")

    def test_constants_alignment(self):
        # Verify constants are aligned with BN254 PLONK requirements
        self.assertEqual(COSET_GENERATOR_OMEGA, 5)
        self.assertEqual(QUOTIENT_LIN_WITNESS, 2)

if __name__ == "__main__":
    unittest.main()