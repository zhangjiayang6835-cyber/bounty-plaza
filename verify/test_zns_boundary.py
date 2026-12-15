import unittest
import sys
import os

# Ensure the ftl_ecc package can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ftl_ecc.bch_syndrome_frame import unpack_zns_metadata_frames

class TestZNSBoundary(unittest.TestCase):
    def test_exact_ceiling_boundary(self):
        """Test that a frame with length exactly equal to frame_ceiling is accepted."""
        ceiling = 64
        frame = b'\x00' * ceiling
        try:
            result = unpack_zns_metadata_frames([frame], ceiling)
            self.assertEqual(len(result), 1)
            self.assertEqual(len(result[0]), ceiling)
        except ValueError as e:
            self.fail(f"unpack_zns_metadata_frames rejected frame of length {ceiling} with ceiling {ceiling}: {e}")

    def test_exceed_ceiling_boundary(self):
        """Test that a frame with length exceeding frame_ceiling is rejected."""
        ceiling = 64
        frame = b'\x00' * (ceiling + 1)
        with self.assertRaisesRegex(ValueError, "VEC-14-EXACT-CEILING-BOUNDARY"):
            unpack_zns_metadata_frames([frame], ceiling)

if __name__ == '__main__':
    unittest.main()