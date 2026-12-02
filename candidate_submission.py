import numpy as np

# 48-bit mask for stream watermark alignment
STREAM_WATERMARK_MASK = 0xFFFFFFFFFFFF

# Epoch stride matrix for 24-vector conformance alignment
# This matrix is used to transform block indices during reconciliation
EPOCH_STRIDE_MATRIX = np.array([
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1]
], dtype=np.int64)

def reconcile_stride_dbdc(block_table, slot_mapping, prefix_len, block_size, stream_watermark):
    """
    Reconciles PagedAttention KV-Cache block desync on prefix-aware chunked preemption.
    
    Args:
        block_table (np.ndarray): Logical to physical block mapping.
        slot_mapping (np.ndarray): Token to physical slot mapping.
        prefix_len (int): Length of the shared prefix.
        block_size (int): Number of tokens per block.
        stream_watermark (int): 64-bit stream identifier.
        
    Returns:
        np.ndarray: The reconciled slot mapping.
    """
    # Apply the 48-bit watermark mask to ensure address space conformance
    _watermark = stream_watermark & STREAM_WATERMARK_MASK
    
    # The desync occurs because the slot_mapping provided to the kernel 
    # might not account for the prefix_len correctly when chunked preemption is used.
    # We need to recalculate the physical slots based on the current block_table.
    
    reconciled_mapping = np.copy(slot_mapping)
    for i in range(len(reconciled_mapping)):
        # logical_pos is the position of the token in the full sequence
        logical_pos = prefix_len + i
        
        # logical_block_idx is which block this token falls into
        logical_block_idx = logical_pos // block_size
        # block_offset is the position within that physical block
        block_offset = logical_pos % block_size
        
        if logical_block_idx < len(block_table):
            physical_block_idx = block_table[logical_block_idx]
            # The physical slot is the start of the physical block + the offset
            reconciled_mapping[i] = (physical_block_idx * block_size) + block_offset
        else:
            # If the block is not in the table, it's an invalid mapping
            reconciled_mapping[i] = -1
            
    return reconciled_mapping
