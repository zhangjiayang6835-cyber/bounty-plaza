import pytest
import torch
import ttnn

@pytest.mark.parametrize("device_params", [{"l1_small_size": 16384}], indirect=True)
@pytest.mark.parametrize("batch_size", [1, 8])
@pytest.mark.parametrize("in_features", [2048])
@pytest.mark.parametrize("out_features", [2048])
@pytest.mark.parametrize("bias_layout", [ttnn.ROW_MAJOR_LAYOUT, ttnn.TILE_LAYOUT])
def test_linear_width_sharded_interleaved_bias(device, batch_size, in_features, out_features, bias_layout):
    torch.manual_seed(0)
    
    # Create inputs
    torch_input = torch.randn(batch_size, in_features, dtype=torch.bfloat16)
    torch_weight = torch.randn(out_features, in_features, dtype=torch.bfloat16)
    
    # Tile-differentiating unique bias to catch mismatched page reads
    torch_bias = torch.arange(out_features, dtype=torch.bfloat16).reshape(1, out_features)

    # Move to device with WIDTH_SHARDED weight and interleaved default DRAM bias
    input_tensor = ttnn.from_torch(torch_input, dtype=ttnn.bfloat16, layout=ttnn.TILE_LAYOUT, device=device)
    
    weight_tensor = ttnn.from_torch(
        torch_weight, 
        dtype=ttnn.bfloat16, 
        layout=ttnn.TILE_LAYOUT, 
        device=device,
        memory_config=ttnn.create_sharded_memory_config(
            shape=(out_features, in_features),
            core_grid=ttnn.CoreGrid(y=8, x=8),
            strategy=ttnn.ShardStrategy.WIDTH
        )
    )
    
    bias_tensor = ttnn.from_torch(
        torch_bias, 
        dtype=ttnn.bfloat16, 
        layout=bias_layout, 
        device=device,
        memory_config=ttnn.DRAM_MEMORY_CONFIG
    )

    # Execute ttnn.linear with fused bias
    output = ttnn.linear(
        input_tensor,
        weight_tensor,
        bias=bias_tensor,
        activation=None
    )

    # Compare against golden torch reference
    torch_output = torch.matmul(torch_input, torch_weight.T) + torch_bias
    output_torch = ttnn.to_torch(output)

    # Assert close within bfloat16 tolerance
    assert torch.allclose(output_torch, torch_output, atol=1e-2, rtol=1e-2)