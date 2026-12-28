"""
Audio Utility for detecting silent intervals in PCM audio.
Ported logic for bad-antics/lateralus-lang#3268.
"""

import math
import struct

def detect_silent_intervals(pcm_data: bytes, threshold: float = 0.01, chunk_size: int = 1024) -> list[tuple[int, int]]:
    """
    Detects silent intervals in PCM audio data.
    
    :param pcm_data: Raw PCM bytes (assuming 16-bit signed little-endian).
    :param threshold: RMS threshold below which audio is considered silent (0.0 to 1.0).
    :param chunk_size: Number of samples per analysis window.
    :return: List of (start_sample, end_sample) tuples representing silent intervals.
    """
    # Unpack 16-bit PCM data
    samples = struct.unpack(f'<{len(pcm_data)//2}h', pcm_data)
    num_samples = len(samples)
    
    silent_intervals = []
    in_silence = False
    start_sample = 0
    
    for i in range(0, num_samples, chunk_size):
        chunk = samples[i:i + chunk_size]
        # Calculate RMS
        sum_squares = sum((s / 32768.0) ** 2 for s in chunk)
        rms = math.sqrt(sum_squares / len(chunk))
        
        is_silent = rms < threshold
        
        if is_silent and not in_silence:
            in_silence = True
            start_sample = i
        elif not is_silent and in_silence:
            in_silence = False
            silent_intervals.append((start_sample, i))
            
    if in_silence:
        silent_intervals.append((start_sample, num_samples))
        
    return silent_intervals

if __name__ == "__main__":
    # Example usage:
    # dummy_data = b'\x00\x00' * 4096
    # print(detect_silent_intervals(dummy_data))
    pass
