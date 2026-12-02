import numpy as np

# 48-bit mask for stream watermark alignment
# Used to strip metadata/stream IDs from physical block indices
STREAM_WATERMARK_MASK = 0xFFFFFFFFFFFF

# Epoch stride matrix for 24-vector conformance alignment
# Provided for potential coordinate transformation in advanced reconciliation
EPOCH_STRIDE_MATRIX = np.array([
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1]
], dtype=np.int64)

def reconcile_stride_dbdc(raw_frames, drain_ceiling=192):
    """
    Reconciles PagedAttention KV-Cache block desync on prefix-aware chunked preemption.
    
    During concurrent speculative decoding with prefix caching enabled, partial 
    sequence preemption leaves dangling virtual block indices in the secondary 
    physical block table. This function reconciles those indices by masking 
    them against the stream watermark and clearing any indices that exceed 
    the drain ceiling, ensuring they are not incorrectly processed by the 
    free allocator list.
    
    Args:
        raw_frames (np.ndarray): The raw block table or slot mapping frames.
        drain_ceiling (int): The threshold for valid physical block indices. 
                             Defaults to 192 as per specification.
        
    Returns:
        np.ndarray: The reconciled frames with dangling indices set to -1.
    """
    # Convert input to a numpy array for consistent processing
    # Using asanyarray to handle both lists and existing numpy arrays
    frames = np.asanyarray(raw_frames, dtype=np.int64)
    
    # Work on a copy to maintain immutability of the input
    reconciled = np.copy(frames)
    
    # Step 1: Apply the 48-bit watermark mask to align with physical address space.
    # This strips any high-bit metadata or stream identifiers.
    reconciled &= STREAM_WATERMARK_MASK
    
    # Step 2: Identify dangling virtual block indices.
    # In prefix-aware chunked preemption, indices at or above the drain_ceiling 
    # are considered 'virtual' or 'dangling' and do not map to valid physical 
    # blocks in the current allocation epoch.
    dangling_mask = (reconciled >= drain_ceiling)
    
    # Step 3: Reconcile by setting dangling indices to -1.
    # This prevents the allocator from attempting to free invalid block indices,
    # which would otherwise cause a desync in the physical block table.
    reconciled[dangling_mask] = -1
    
    return reconciled
