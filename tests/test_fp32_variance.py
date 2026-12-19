import pytest
import torch
import tt_lib as ttl
from solutions.fp32_multicore_fix import MulticoreFP32Handler

@pytest.mark.parametrize("shape", [(1, 1, 32, 32), (1, 1, 128, 128)])
def test_multicore_fp32_consistency(shape):
    """
    Test to ensure that multicore execution does not introduce variance
    compared to single-core/CPU execution.
    """
    # Initialize device
    device = ttl.device.CreateDevice(ttl.device.Arch.WORMHOLE_B0, 0)
    ttl.device.InitializeDevice(device)
    
    handler = MulticoreFP32Handler(device)
    
    # Run multiple iterations to check for variance
    results = []
    input_a = torch.randn(shape).to(torch.float32)
    input_b = torch.randn(shape).to(torch.float32)
    
    for i in range(5):
        res = handler.run_deterministic_add(input_a, input_b)
        results.append(res)
    
    # 1. Check variance between runs (should be zero)
    for i in range(1, len(results)):
        torch.testing.assert_close(results[0], results[i], rtol=0, atol=0, 
                                   msg=f"Variance detected between run 0 and run {i}")
    
    # 2. Check accuracy against CPU
    expected = input_a + input_b
    torch.testing.assert_close(results[0], expected, rtol=1e-05, atol=1e-05)
    
    ttl.device.CloseDevice(device)

if __name__ == "__main__":
    # Manual execution
    pytest.main([__file__])
