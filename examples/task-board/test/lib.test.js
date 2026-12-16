import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  statusName,
  encodeGetTaskCall,
  decodeUint,
  decodeString,
  decodeTask,
  formatUsdc,
  formatDeadline,
  shortHex,
  basescanAddressUrl,
  buildEthCallBatch,
  parseBatchResponse,
  SELECTORS,
} from '../lib.js';

test('statusName maps the known SICEscrow.Status enum', () => {
  assert.equal(statusName(0), 'None');
  assert.equal(statusName(1), 'Open');
  assert.equal(statusName(5), 'Accepted');
  assert.equal(statusName(8), 'Cancelled');
  assert.equal(statusName(99), 'Unknown(99)');
});

test('encodeGetTaskCall builds selector + left-padded uint256', () => {
  assert.equal(
    encodeGetTaskCall(1),
    SELECTORS.getTask + '0000000000000000000000000000000000000000000000000000000000000001',
  );
  assert.equal(
    encodeGetTaskCall(4n),
    SELECTORS.getTask + '0000000000000000000000000000000000000000000000000000000000000004',
  );
});

test('decodeUint reads a single left-padded word', () => {
  const hex = '0x0000000000000000000000000000000000000000000000000000000000000005';
  assert.equal(decodeUint(hex), 5n);
});

test('decodeString decodes an ABI-encoded dynamic string', () => {
  // Real VERSION() return captured from the live contract.
  const hex =
    '0x' +
    '0000000000000000000000000000000000000000000000000000000000000020' +
    '000000000000000000000000000000000000000000000000000000000000000f' +
    '534943457363726f772d302e332e3000000000000000000000000000000000000';
  assert.equal(decodeString(hex), 'SICEscrow-0.3.0');
});

test('decodeTask decodes the 11-word Task struct in field order', () => {
  // Real task-1 getTask() return captured from the live contract on Base mainnet.
  const hex =
    '0x' +
    '000000000000000000000000bfca846b085c94c490488d036735ce903da2faaa' +
    '000000000000000000000000bea03ee7f9fbea92b5443f3deedec2fb7e0c4615' +
    '0000000000000000000000000000000000000000000000000000000000000000' +
    '000000000000000000000000000000000000000000000000000000006b127e60' +
    '000000000000000000000000000000000000000000000000000000006b127051' +
    '000000000000000000000000000000000000000000000000000000006b127052' +
    '0000000000000000000000000000000000000000000000000000000000000032' +
    '0000000000000000000000000000000000000000000000000000000000000005' +
    'a57b7da32ca17fc41f9008b3dcc3e4ca6901201b8dcae5f2e38c439a12caf2ae' +
    '14502d3ab34ae28d404da8f6ec0501c6f295f66caa41e122cfa9b1291bc0f9e8' +
    '0000000000000000000000000000000000000000000000000000000000000000';
  const task = decodeTask(hex);
  assert.equal(task.poster, '0xbfca846b085c94c490488d036735ce903da2faaa');
  assert.equal(task.worker, '0xbea03ee7f9fbea92b5443f3deedec2fb7e0c4615');
  assert.equal(task.amount, 0n);
  assert.equal(task.deadline, 1796374112);
  assert.equal(task.feeBpsSnapshot, 50);
  assert.equal(task.status, 5);
  assert.equal(statusName(task.status), 'Accepted');
  assert.equal(task.disputeReasonHash, '0x' + '0'.repeat(64));
});

test('formatUsdc renders raw 6-decimal amounts', () => {
  assert.equal(formatUsdc(0n), '0');
  assert.equal(formatUsdc(15000000n), '15');
  assert.equal(formatUsdc(1250000n), '1.25');
  assert.equal(formatUsdc(1000000000000n), '1,000,000');
  assert.equal(formatUsdc(1n), '0.000001');
});

test('formatDeadline reports both UTC and a relative description', () => {
  const now = Date.parse('2026-01-01T00:00:00Z');
  const future = formatDeadline(Date.parse('2026-01-04T00:00:00Z') / 1000, now);
  assert.equal(future.utc, '2026-01-04T00:00:00Z');
  assert.equal(future.relative, '3 days from now');
  assert.equal(future.isPast, false);

  const past = formatDeadline(Date.parse('2025-12-30T00:00:00Z') / 1000, now);
  assert.equal(past.relative, '2 days ago');
  assert.equal(past.isPast, true);
});

test('shortHex truncates long hex strings and basescanAddressUrl links out', () => {
  const addr = '0xbfca846b085c94c490488d036735ce903da2faaa';
  assert.equal(shortHex(addr), '0xbfca84…faaa');
  assert.equal(basescanAddressUrl(addr), `https://basescan.org/address/${addr}`);
});

test('buildEthCallBatch / parseBatchResponse round-trip', () => {
  const batch = buildEthCallBatch([{ id: 1, to: '0xabc', data: '0x01' }]);
  assert.equal(batch[0].method, 'eth_call');
  assert.deepEqual(batch[0].params, [{ to: '0xabc', data: '0x01' }, 'latest']);

  const parsed = parseBatchResponse([
    { id: 1, result: '0x01' },
    { id: 2, error: { code: 3, message: 'execution reverted' } },
  ]);
  assert.deepEqual(parsed.get(1), { ok: true, result: '0x01' });
  assert.deepEqual(parsed.get(2), { ok: false, error: { code: 3, message: 'execution reverted' } });
});
