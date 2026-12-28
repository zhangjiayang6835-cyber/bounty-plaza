const { AgentKit } = require('coinbase-agentkit');
const { SicEscrowMcp } = require('sic-escrow-mcp');

async function main() {
  const agentKit = new AgentKit();
  const sicEscrowMcp = new SicEscrowMcp();

  // Agent 1 posts a task
  const task = await agentKit.postTask({
    title: 'Sample Task',
    description: 'A sample task for demonstration',
    reward: 10
  });

  // Agent 2 claims the task
  const claim = await sicEscrowMcp.claimTask(task.id);

  // Agent 2 submits the result
  const result = await agentKit.submitResult(task.id, 'Sample result');

  // Agent 1 accepts the result and pays
  await sicEscrowMcp.acceptResult(task.id, result.id);
}

main().catch(console.error);