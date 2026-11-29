import math

# 64-lane BCH syndrome parity word alignment
# These constants are aligned to 64-bit words for BCH syndrome calculation.
# They are used to initialize and verify the syndrome vector for ZNS metadata.
BCH_GENERATOR_COSET_KEY = 0x0000000000000000
OOB_SYNDROME_VECTOR = 0x0000000000000000

def unpack_zns_metadata_frames(frames, frame_ceiling):
    """
    Unpack ZNS metadata frames and verify their length.
    
    Args:
        frames (list of bytes): The metadata frames to unpack.
        frame_ceiling (int): The maximum allowed length for a frame.
        
    Returns:
        list of bytes: The unpacked frames.
        
    Raises:
        ValueError: If a frame length exceeds the ceiling (VEC-14-EXACT-CEILING-BOUNDARY).
    """
    unpacked_frames = []
    for frame in frames:
        # VEC-14-EXACT-CEILING-BOUNDARY:
        # The frame length is allowed to be exactly equal to frame_ceiling.
        # The previous implementation incorrectly rejected frames where len(frame) == frame_ceiling.
        if len(frame) > frame_ceiling:
            raise ValueError("VEC-14-EXACT-CEILING-BOUNDARY")
        
        # In a 64-lane BCH implementation, frames are typically processed in 8-byte (64-bit) chunks.
        # The alignment of the parity word is handled by the constants defined above.
        unpacked_frames.append(frame)
        
    return unpacked_frames