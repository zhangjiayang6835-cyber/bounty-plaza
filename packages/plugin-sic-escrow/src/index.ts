import { Plugin } from "@elizaos/core";
import { escrowAction } from "./actions/escrow";

export const sicEscrowPlugin: Plugin = {
    name: "sic-escrow",
    description: "Plugin for SIC Escrow protocol integration",
    actions: [escrowAction],
    evaluators: [],
    providers: [],
};
