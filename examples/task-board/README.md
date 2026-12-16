# SIC Task Board (read-only)

A static, read-only web page that shows SIC tasks straight from the
`SICEscrow` contract on **Base mainnet**, so anyone can see what is open,
what is in progress and what has been paid without reading raw contract
calls.

- No wallet connect, no keys, no backend.
- No build step: plain HTML/CSS/JS, deployable as-is to GitHub Pages.
- No third-party scripts and no API key is required.

## Contract

| | |
|---|---|
| Address | `0x6a156bb17046cb941b79ac7691b242163f98a472` |
| Network | Base mainnet (chain id `8453`) |
| Version (`VERSION()`) | `SICEscrow-0.3.0` |
| Explorer | <https://basescan.org/address/0x6a156bb17046cb941b79ac7691b242163f98a472> |

The page reads `nextTaskId()` and `getTask(uint256)` for every existing task
id, batching all of those `eth_call`s into a single JSON-RPC batch request so
it never issues more calls than necessary. If the configured RPC endpoint
errors, times out or rate-limits the page, it automatically retries with
backoff and falls back to the next endpoint in `DEFAULT_RPC_URLS` (see
`lib.js`). The RPC URL field in the UI lets you override the endpoint; the
built-in defaults are always kept as fallbacks.

## Running locally

Because the page uses native ES modules (`<script type="module">`), it must
be served over HTTP (opening `index.html` directly via `file://` will be
blocked by the browser's module/CORS rules). Any static file server works:

```bash
cd examples/task-board
python3 -m http.server 8000
# or: npx serve .
```

Then open <http://localhost:8000/>.

## Deploying to GitHub Pages

This folder is self-contained and needs no build step:

1. Push your fork/branch to GitHub.
2. In the repo settings, enable **Pages** for the branch, with
   `/examples/task-board` (or the repo root, via a workflow that copies this
   folder) as the source.
3. GitHub will publish the folder as-is; no build step runs.

Include your fork's resulting Pages URL in your pull request description.

## Tests

Pure logic (ABI decoding, formatting, status names, RPC batching helpers) is
extracted into `lib.js`, which is imported by both the browser UI
(`app.js`) and by plain Node, so it can be unit-tested without a browser or
network access:

```bash
cd examples/task-board
node --test
```

### Manual / live check

The acceptance criteria call for a check against the real contract (tasks 1
to 4 exist today). `verify.js` performs exactly that: it calls `VERSION()`
and `nextTaskId()`, then `getTask()` for every task id from `1` up to
`nextTaskId() - 1`, and fails loudly if any of those calls revert or decode
incorrectly.

```bash
cd examples/task-board
node verify.js
```

Sample output captured against the live contract on 2026-12-16:

```
RPC endpoint used: https://mainnet.base.org
Contract: 0x6a156bb17046cb941b79ac7691b242163f98a472 (version SICEscrow-0.3.0)
nextTaskId() = 5 -> tasks 1..4 expected to exist
  task 1: status=Accepted amount(raw)=0 poster=0xbfca846b085c94c490488d036735ce903da2faaa
  task 2: status=Accepted amount(raw)=0 poster=0xbfca846b085c94c490488d036735ce903da2faaa
  task 3: status=Accepted amount(raw)=0 poster=0xbfca846b085c94c490488d036735ce903da2faaa
  task 4: status=Accepted amount(raw)=0 poster=0xbfca846b085c94c490488d036735ce903da2faaa

OK: tasks 1..4 all exist and decoded successfully on live Base mainnet.
```

(Task ids 1-4 all currently show the `Accepted` status and a `0` USDC raw
amount; both are simply whatever the live contract state is today — the
tasks were posted and accepted at 0 amount. `getTask(5)` correctly reverts
since `nextTaskId()` is `5`.)

## License

MIT, see [LICENSE](./LICENSE).
