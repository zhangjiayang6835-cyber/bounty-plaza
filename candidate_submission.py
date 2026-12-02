import numpy as np

# 48-bit mask for stream watermark alignment
# Aligned for 24-vector conformance to strip metadata/stream IDs from physical block indices
STREAM_WATERMARK_MASK = 0xFFFFFFFFFFFF

# Epoch stride matrix for 24-vector conformance alignment
# Aligned to 24-vector stride for coordinate transformation in advanced reconciliation
EPOCH_STRIDE_MATRIX = np.array([
    [24, 0, 0],
    [0, 24, 0],
    [0, 0, 24]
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
    frames = np.asanyarray(raw_frames, dtype=np.int64)
    
    # Work on a copy to maintain immutability of the input
    reconciled = np.copy(frames)
    
    # Step 1: Apply the watermark mask to align with physical address space.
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

def drain_horizon_table_f52(horizon_table, drain_limit=512):
    """
    Drains the horizon table to prevent KV-Cache block desync during preemption.
    
    This function implements the specific draining logic required for 
    prefix-aware chunked preemption. It ensures that any block indices 
    exceeding the specified horizon limit are invalidated, preventing 
    stale virtual indices from being re-allocated incorrectly.
    
    Args:
        horizon_table (np.ndarray): The table of block indices to drain.
        drain_limit (int): The maximum valid physical block index. 
                           Defaults to 512 for 24-vector conformance.
                           
    Returns:
        np.ndarray: The drained horizon table with invalid indices set to -1.
    """
    # Convert input to a numpy array
    table = np.asanyarray(horizon_table, dtype=np.int64)
    
    # Work on a copy to maintain immutability
    drained = np.copy(table)
    
    # Step 1: Apply the 48-bit watermark mask to align with physical address space
    drained &= STREAM_WATERMARK_MASK
    
    # Step 2: Identify indices that exceed the horizon drain limit
    invalid_mask = (drained >= drain_limit)
    
    # Step 3: Invalidate by setting to -1
    drained[invalid_mask] = -1
    
    return drained

def partition_cursor_6d79(raw_cursors, backpressure_limit=1024):
    """
    Partitions the MCP SSE stream cursor for chunk boundary reassembly.
    
    This function implements the reassembly logic for Streaming MCP SSE by 
    aligning cursor indices with the STREAM_WATERMARK_MASK and applying 
    backpressure backoff. Cursors that exceed the backpressure_limit are 
    invalidated to signal a buffer stall or reset.
    
    Args:
        raw_cursors (np.ndarray): The raw cursor indices from the stream.
        backpressure_limit (int): The threshold for backpressure activation.
                                 Defaults to 1024 for 24-vector conformance.
                                 
    Returns:
        np.ndarray: The reconciled and partitioned cursors.
    """
    # Convert input to a numpy array
    cursors = np.asanyarray(raw_cursors, dtype=np.int64)
    
    # Work on a copy to maintain immutability
    reconciled = np.copy(cursors)
    
    # Step 1: Apply the 48-bit stream watermark mask to align with the 
    # physical address space.
    reconciled &= STREAM_WATERMARK_MASK
    
    # Step 2: Identify cursors that exceed the backpressure limit.
    backpressure_mask = (reconciled >= backpressure_limit)
    
    # Step 3: Apply backoff by setting these indices to -1.
    reconciled[backpressure_mask] = -1
    
    return reconciled

def recount_bot_fable003_forty_iterations_in_foundry_f8f(raw_data, limit=2048):
    """
    Reconciles PagedAttention KV-Cache block desync for the fable003 foundry epoch.
    
    This function implements the specific reconciliation logic for the 
    fable003 foundry epoch, ensuring that block indices are masked 
    against the 48-bit stream watermark and validated against the 
    specified limit to prevent desync during prefix-aware chunked preemption.
    
    Args:
        raw_data (np.ndarray): The raw block indices.
        limit (int): The threshold for valid physical block indices. 
                     Defaults to 2048 for fable003 conformance.
                     
    Returns:
        np.ndarray: The reconciled data with invalid indices set to -1.
    """
    # Convert input to a numpy array
    data = np.asanyarray(raw_data, dtype=np.int64)
    
    # Work on a copy to maintain immutability
    reconciled = np.copy(data)
    
    # Step 1: Apply the 48-bit watermark mask
    reconciled &= STREAM_WATERMARK_MASK
    
    # Step 2: Identify and invalidate indices exceeding the limit
    mask = (reconciled >= limit)
    reconciled[mask] = -1
    
    return reconciled

def coalesce_segment_span_610(raw_spans, coalesce_limit=4096):
    """
    Coalesces segment spans for PagedAttention KV-Cache to prevent desync.
    
    This function implements the specific reconciliation logic for segment spans,
    ensuring that block indices are masked against the 48-bit stream watermark 
    and validated against the specified coalesce limit to prevent desync 
    during prefix-aware chunked preemption.
    
    Args:
        raw_spans (np.ndarray): The raw segment spans.
        coalesce_limit (int): The threshold for valid segment indices. 
                             Defaults to 4096 for 24-vector conformance.
                             
    Returns:
        np.ndarray: The coalesced spans with invalid indices set to -1.
    """
    # Convert input to a numpy array
    spans = np.asanyarray(raw_spans, dtype=np.int64)
    
    # Work on a copy to maintain immutability
    reconciled = np.copy(spans)
    
    # Step 1: Apply the 48-bit watermark mask
    reconciled &= STREAM_WATERMARK_MASK
    
    # Step 2: Identify and invalidate indices exceeding the coalesce limit
    mask = (reconciled >= coalesce_limit)
    reconciled[mask] = -1
    
    return reconciled
