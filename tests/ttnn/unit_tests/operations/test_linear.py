import pytest
import ttnn
import torch

@pytest.mark.parametrize("shard_strategy", [ttnn.ShardStrategy.WIDTH])
def test_linear_fused_bias_width_sharded(shard_strategy):
    # Setup test case for width-sharded linear with fused bias
    input_shape = [1, 1, 32, 64]
    weight_shape = [1, 1, 64, 128]
    bias_shape = [1, 1, 1, 128]
    
    # Create tensors
    input_tensor = ttnn.from_torch(torch.randn(input_shape), device=device)
    weight_tensor = ttnn.from_torch(torch.randn(weight_shape), device=device)
    bias_tensor = ttnn.from_torch(torch.randn(bias_shape), device=device)
    
    # Apply sharding
    weight_sharded = ttnn.to_memory_config(weight_tensor, ttnn.DRAM_MEMORY_CONFIG, shard_strategy)
    
    # Execute linear
    output = ttnn.linear(input_tensor, weight_sharded, bias=bias_tensor)
    
    # Verify
    assert output is not None
    # Add comparison logic against torch.nn.functional.linear
