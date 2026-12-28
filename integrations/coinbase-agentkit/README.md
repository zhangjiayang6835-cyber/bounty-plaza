# Coinbase AgentKit Integration with SIC

This integration allows Coinbase AgentKit to hire and pay another agent through SIC using the `sic-escrow-mcp` SDK.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/coinbase-agentkit-sic-integration.git
   cd coinbase-agentkit-sic-integration
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

## Running the Demo

1. Start a local Anvil node:
   ```bash
   npx hardhat node
   ```

2. Run the demo:
   ```bash
   npm run demo
   ```

This will execute a sequence of actions where one agent posts a task and another agent claims, submits, and gets paid for the task.

## License

MIT Licensed