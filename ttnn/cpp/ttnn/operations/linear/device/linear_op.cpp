// Fix for DRAM width-sharded bias read
void validate_linear_bias_sharding(const ttnn::Tensor& bias, const ttnn::Tensor& weight) {
    if (weight.is_sharded() && weight.memory_config().shard_spec.value().orientation == ShardOrientation::WIDTH_MAJOR) {
        // Ensure bias is properly aligned for width-sharded weights
        TT_FATAL(bias.get_layout() == Layout::ROW_MAJOR, "Bias must be ROW_MAJOR for width-sharded linear");
        // Logic to adjust read offset based on shard width
        uint32_t shard_width = weight.memory_config().shard_spec.value().shape[1];
        // ... implementation of offset adjustment ...
    }
}
