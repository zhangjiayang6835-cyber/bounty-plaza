// Pure, framework-agnostic helpers shared by the browser UI (app.js),
// the live manual-check script (verify.js) and the unit tests (test/lib.test.js).
// No network, DOM or Node-only APIs are used here so the same code runs
// unmodified in the browser and in plain Node.

export const CONTRACT_ADDRESS = '0x6a156bb17046cb941b79ac7691b242163f98a472';
export const CHAIN_ID = 8453; // Base mainnet
export const USDC_DECIMALS = 6;

// Public read-only RPC endpoints. The first is the official Base endpoint;
// the rest are used as automatic fallbacks if it is slow, rate-limited or down.
export const DEFAULT_RPC_URLS = [
  'https://mainnet.base.org',
  'https://base-rpc.publicnode.com',
  'https://1rpc.io/base',
];

// SICEscrow.Status enum order, from the verified contract source
// (src/SICEscrow.sol): None, Open, Assigned, Submitted, Disputed,
// Accepted, Refunded, Resolved, Cancelled.
export const STATUS_NAMES = [
  'None',
  'Open',
  'Assigned',
  'Submitted',
  'Disputed',
  'Accepted',
  'Refunded',
  'Resolved',
  'Cancelled',
];

// 4-byte selectors, precomputed as keccak256(signature).slice(0, 4).
// Hardcoded (rather than computed at runtime) so the page needs no keccak
// implementation and no third-party library.
export const SELECTORS = {
  VERSION: '0xffa1ad74', // VERSION()
  nextTaskId: '0xfdc3d8d7', // nextTaskId()
  getTask: '0x1d65e77e', // getTask(uint256)
};

export function statusName(status) {
  return STATUS_NAMES[status] ?? `Unknown(${status})`;
}

export function toWord(value) {
  return BigInt(value).toString(16).padStart(64, '0');
}

export function encodeGetTaskCall(taskId) {
  return SELECTORS.getTask + toWord(taskId);
}

function stripHexPrefix(hex) {
  return hex.startsWith('0x') || hex.startsWith('0X') ? hex.slice(2) : hex;
}

export function splitWords(hex) {
  const body = stripHexPrefix(hex);
  const words = [];
  for (let i = 0; i + 64 <= body.length; i += 64) {
    words.push(body.slice(i, i + 64));
  }
  return words;
}

export function decodeUint(hex) {
  const [word] = splitWords(hex);
  return BigInt('0x' + word);
}

export function decodeAddress(word) {
  return '0x' + word.slice(-40);
}

export function hexToUtf8(hex) {
  const clean = stripHexPrefix(hex);
  const bytes = new Uint8Array(clean.length / 2);
  for (let i = 0; i < bytes.length; i++) {
    bytes[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
  }
  return new TextDecoder('utf-8').decode(bytes);
}

// Decodes a single ABI-encoded `string` return value (offset + length + data).
export function decodeString(hex) {
  const words = splitWords(hex);
  const length = Number(BigInt('0x' + words[1]));
  const dataHex = words.slice(2).join('').slice(0, length * 2);
  return hexToUtf8(dataHex);
}

const TASK_FIELDS = [
  'poster',
  'worker',
  'amount',
  'deadline',
  'postedAt',
  'submittedAt',
  'feeBpsSnapshot',
  'status',
  'specHash',
  'resultHash',
  'disputeReasonHash',
];

// Decodes the struct returned by getTask(uint256). The struct has no
// dynamic-length members, so every field occupies exactly one 32-byte word
// in the order declared in SICEscrow.Task.
export function decodeTask(hex) {
  const words = splitWords(hex);
  if (words.length !== TASK_FIELDS.length) {
    throw new Error(`expected ${TASK_FIELDS.length} words, got ${words.length}`);
  }
  const raw = Object.fromEntries(TASK_FIELDS.map((name, i) => [name, words[i]]));
  return {
    poster: decodeAddress(raw.poster),
    worker: decodeAddress(raw.worker),
    amount: BigInt('0x' + raw.amount),
    deadline: Number(BigInt('0x' + raw.deadline)),
    postedAt: Number(BigInt('0x' + raw.postedAt)),
    submittedAt: Number(BigInt('0x' + raw.submittedAt)),
    feeBpsSnapshot: Number(BigInt('0x' + raw.feeBpsSnapshot)),
    status: Number(BigInt('0x' + raw.status)),
    specHash: '0x' + raw.specHash,
    resultHash: '0x' + raw.resultHash,
    disputeReasonHash: '0x' + raw.disputeReasonHash,
  };
}

// Formats a raw USDC amount (6 decimals) as a human string, e.g. 15000000n -> "15".
export function formatUsdc(raw, decimals = USDC_DECIMALS) {
  const base = 10n ** BigInt(decimals);
  const whole = raw / base;
  const frac = raw % base;
  const wholeStr = whole.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  if (frac === 0n) return wholeStr;
  const fracStr = frac.toString().padStart(decimals, '0').replace(/0+$/, '');
  return `${wholeStr}.${fracStr}`;
}

// Returns both an absolute UTC timestamp and a human relative description
// (e.g. "in 3 days" / "2 days ago") for a unix-seconds deadline.
export function formatDeadline(unixSeconds, nowMs = Date.now()) {
  const deadlineMs = unixSeconds * 1000;
  const utc = new Date(deadlineMs).toISOString().replace('.000Z', 'Z');
  const diffSeconds = Math.round((deadlineMs - nowMs) / 1000);
  const past = diffSeconds < 0;
  const abs = Math.abs(diffSeconds);
  const units = [
    ['year', 31536000],
    ['day', 86400],
    ['hour', 3600],
    ['minute', 60],
    ['second', 1],
  ];
  let relative = 'just now';
  for (const [name, secs] of units) {
    if (abs >= secs) {
      const n = Math.floor(abs / secs);
      relative = `${n} ${name}${n === 1 ? '' : 's'} ${past ? 'ago' : 'from now'}`;
      break;
    }
  }
  return { utc, relative, isPast: past };
}

export function shortHex(hex, lead = 6, trail = 4) {
  if (hex.length <= 2 + lead + trail) return hex;
  return `${hex.slice(0, 2 + lead)}…${hex.slice(-trail)}`;
}

export function basescanAddressUrl(address) {
  return `https://basescan.org/address/${address}`;
}

// Builds a single JSON-RPC 2.0 batch request body for an array of
// { id, to, data } eth_call descriptors, so the page never issues more
// than one HTTP request per logical "fetch" step.
export function buildEthCallBatch(calls) {
  return calls.map(({ id, to, data }) => ({
    jsonrpc: '2.0',
    id,
    method: 'eth_call',
    params: [{ to, data }, 'latest'],
  }));
}

// Parses a JSON-RPC batch response into a Map keyed by request id, with
// each entry either { ok: true, result } or { ok: false, error }.
export function parseBatchResponse(body) {
  const list = Array.isArray(body) ? body : [body];
  const byId = new Map();
  for (const entry of list) {
    if (entry.error) {
      byId.set(entry.id, { ok: false, error: entry.error });
    } else {
      byId.set(entry.id, { ok: true, result: entry.result });
    }
  }
  return byId;
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// Posts a JSON-RPC batch to the first RPC endpoint that answers, retrying
// each endpoint with a short backoff before moving to the next one. This is
// the single place that talks to the network so both the browser UI and the
// Node verification script share identical retry/fallback behaviour.
export async function rpcBatchWithFallback(rpcUrls, batchBody, { timeoutMs = 8000, retriesPerUrl = 2 } = {}) {
  let lastError;
  for (const url of rpcUrls) {
    for (let attempt = 0; attempt <= retriesPerUrl; attempt++) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(batchBody),
          signal: controller.signal,
        });
        clearTimeout(timer);
        if (!res.ok) {
          throw new Error(`RPC ${url} returned HTTP ${res.status}`);
        }
        const json = await res.json();
        return { url, results: parseBatchResponse(json) };
      } catch (err) {
        clearTimeout(timer);
        lastError = err;
        if (attempt < retriesPerUrl) {
          await sleep(300 * 2 ** attempt);
        }
      }
    }
  }
  throw new Error(`All RPC endpoints failed: ${lastError?.message ?? lastError}`);
}
