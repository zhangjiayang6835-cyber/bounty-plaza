#!/usr/bin/env node
// Manual/documented check against the *live* SICEscrow contract on Base
// mainnet, per the bounty's acceptance criteria ("tasks 1 to 4 exist today").
//
// Run with: node verify.js [rpcUrl]
//
// It calls nextTaskId() and VERSION(), then getTask(id) for every id from 1
// up to (but not including) nextTaskId, and fails loudly if any of those
// calls revert or come back malformed. It is deliberately independent of
// app.js / the DOM so it can run in CI or a terminal with no browser.

import {
  CONTRACT_ADDRESS,
  DEFAULT_RPC_URLS,
  SELECTORS,
  decodeUint,
  decodeString,
  decodeTask,
  encodeGetTaskCall,
  statusName,
  rpcBatchWithFallback,
} from './lib.js';

async function main() {
  const rpcUrls = process.argv[2] ? [process.argv[2], ...DEFAULT_RPC_URLS] : DEFAULT_RPC_URLS;

  const { url, results: head } = await rpcBatchWithFallback(rpcUrls, [
    { jsonrpc: '2.0', id: 'version', method: 'eth_call', params: [{ to: CONTRACT_ADDRESS, data: SELECTORS.VERSION }, 'latest'] },
    { jsonrpc: '2.0', id: 'nextTaskId', method: 'eth_call', params: [{ to: CONTRACT_ADDRESS, data: SELECTORS.nextTaskId }, 'latest'] },
  ]);

  const versionEntry = head.get('version');
  const nextIdEntry = head.get('nextTaskId');
  if (!versionEntry?.ok || !nextIdEntry?.ok) {
    throw new Error('nextTaskId()/VERSION() call failed: ' + JSON.stringify({ versionEntry, nextIdEntry }));
  }

  const version = decodeString(versionEntry.result);
  const nextTaskId = decodeUint(nextIdEntry.result);
  const lastTaskId = nextTaskId - 1n;

  console.log(`RPC endpoint used: ${url}`);
  console.log(`Contract: ${CONTRACT_ADDRESS} (version ${version})`);
  console.log(`nextTaskId() = ${nextTaskId} -> tasks 1..${lastTaskId} expected to exist`);

  if (lastTaskId < 1n) {
    throw new Error(`expected at least one existing task, got nextTaskId=${nextTaskId}`);
  }

  const taskCalls = [];
  for (let id = 1n; id <= lastTaskId; id++) {
    taskCalls.push({
      jsonrpc: '2.0',
      id: Number(id),
      method: 'eth_call',
      params: [{ to: CONTRACT_ADDRESS, data: encodeGetTaskCall(id) }, 'latest'],
    });
  }

  const { results: taskResults } = await rpcBatchWithFallback([url, ...rpcUrls], taskCalls);

  let failures = 0;
  for (let id = 1n; id <= lastTaskId; id++) {
    const entry = taskResults.get(Number(id));
    if (!entry?.ok) {
      failures++;
      console.error(`  task ${id}: FAILED getTask reverted/errored: ${JSON.stringify(entry?.error)}`);
      continue;
    }
    const task = decodeTask(entry.result);
    console.log(`  task ${id}: status=${statusName(task.status)} amount(raw)=${task.amount} poster=${task.poster}`);
  }

  if (failures > 0) {
    throw new Error(`${failures} of ${lastTaskId} existing tasks failed to decode`);
  }

  console.log(`\nOK: tasks 1..${lastTaskId} all exist and decoded successfully on live Base mainnet.`);
}

main().catch((err) => {
  console.error('\nVERIFY FAILED:', err.message ?? err);
  process.exitCode = 1;
});
