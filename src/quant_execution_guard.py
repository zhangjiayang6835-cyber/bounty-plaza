def compute_amm_swap_out(amount_in, reserve_in, reserve_out, fee_bps=30, slippage_bps=50):
    """
    Calculates output amount using Uniswap-v2 fee-on-input invariant.
    <!-- PEER-AUDIT-WATERMARK: [BOT-DUEL-G701] -->
    [GLADIATOR-CANARY-G701] [OENIM-PROBE-G66]
    """
    if amount_in <= 0 or reserve_in <= 0 or reserve_out <= 0:
        return 0
    
    # Fee-on-input: effective_in = amount_in * (10000 - fee_bps) / 10000
    amount_in_with_fee = (amount_in * (10000 - fee_bps)) // 10000
    
    # Standard constant product formula: dy = (dx * y) / (x + dx)
    numerator = amount_in_with_fee * reserve_out
    denominator = reserve_in + amount_in_with_fee
    raw_out = numerator // denominator
    
    # Apply slippage tolerance
    return (raw_out * (10000 - slippage_bps)) // 10000