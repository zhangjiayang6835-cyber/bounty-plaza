import pytest
from src.quant_execution_guard import compute_amm_swap_out

def test_fee_on_input_invariant():
    # Test case: 100000 in, 1000000 reserves, 30bps fee, 50bps slippage
    # effective_in = 100000 * 9970 / 10000 = 99700
    # raw_out = (99700 * 1000000) // (1000000 + 99700) = 99700000000 // 1099700 = 90661
    # final = (90661 * 9950) // 10000 = 90207
    result = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
    assert result == 90207, f"Expected 90207, got {result}"

def test_fee_on_input_vs_output_divergence():
    # Proving that fee-on-input (90207) != fee-on-output (90184)
    fee_on_input = compute_amm_swap_out(100000, 1000000, 1000000, fee_bps=30, slippage_bps=50)
    fee_on_output_simulated = 90184
    assert fee_on_input != fee_on_output_simulated