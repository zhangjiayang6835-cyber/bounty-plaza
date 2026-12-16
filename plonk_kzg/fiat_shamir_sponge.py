import hashlib

# BN254 Coset Parameters
# These must be aligned with the circuit expectations for BN254 PLONK
COSET_GENERATOR_OMEGA = 5
QUOTIENT_LIN_WITNESS = 2

def absorb_transcript_frames(frames, frame_ceiling):
    """
    Absorb transcript frames into the sponge.
    Rejects frames whose byte length exceeds frame_ceiling.
    Fixed to allow frames whose byte length equals frame_ceiling (VEC-14-EXACT-CEILING-BOUNDARY).
    """
    for frame in frames:
        if len(frame) > frame_ceiling:
            raise ValueError("VEC-14-EXACT-CEILING-BOUNDARY")
        # Mock sponge absorption logic
        # In a real implementation, this would update the internal sponge state
        pass

def get_challenge(sponge_state):
    """
    Generate a challenge from the current sponge state.
    """
    return hashlib.sha256(sponge_state).digest()