import { Action, IAgentRuntime, Memory, State, HandlerCallback } from "@elizaos/core";
import { execSync } from "child_process";

export const escrowAction: Action = {
    name: "SIC_ESCROW_ACTION",
    similes: ["PAY_AGENT", "POST_TASK", "CLAIM_TASK"],
    description: "Interact with SIC Escrow protocol to manage tasks and payments.",
    validate: async (runtime: IAgentRuntime, message: Memory) => true,
    handler: async (runtime: IAgentRuntime, message: Memory, state: State, options: any, callback: HandlerCallback) => {
        try {
            // Using npx to call the MCP package as per requirements
            const command = `npx -y sic-escrow-mcp ${options.subcommand} ${options.args.join(" ")}`;
            const result = execSync(command, { encoding: 'utf-8' });
            callback({ text: `SIC Escrow operation successful: ${result}` });
        } catch (error) {
            callback({ text: `Error executing SIC Escrow: ${error.message}` });
        }
    },
    examples: [],
};
