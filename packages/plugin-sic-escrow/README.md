# SIC Escrow Plugin for ElizaOS

This plugin allows Eliza agents to interact with the [SIC Escrow Protocol](https://github.com/siccfo/sic-escrow).

## Installation
Add this package to your `package.json` dependencies and register it in your agent character file.

## Usage
The plugin uses `npx -y sic-escrow-mcp` under the hood. 

### Local Testing (Anvil)
1. Start your local Anvil node.
2. Ensure `USDC_ADDRESS` and `RPC_URL` are set in your environment.
3. Run the agent with the plugin enabled.
4. Trigger the action:
   `npx -y sic-escrow-mcp post --amount 100 --description "Task description"`

See [SIC Task Board](https://siccfo.github.io/sic-escrow/) for more details.
