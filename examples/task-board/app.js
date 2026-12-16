import {
  CONTRACT_ADDRESS,
  CHAIN_ID,
  DEFAULT_RPC_URLS,
  SELECTORS,
  STATUS_NAMES,
  statusName,
  encodeGetTaskCall,
  decodeUint,
  decodeString,
  decodeTask,
  formatUsdc,
  formatDeadline,
  shortHex,
  basescanAddressUrl,
  rpcBatchWithFallback,
} from './lib.js';

const els = {
  rpcInput: document.getElementById('rpc-url'),
  resetRpc: document.getElementById('reset-rpc'),
  refresh: document.getElementById('refresh'),
  statusFilter: document.getElementById('status-filter'),
  statusMsg: document.getElementById('status-message'),
  contractAddr: document.getElementById('contract-address'),
  contractLink: document.getElementById('contract-link'),
  version: document.getElementById('contract-version'),
  activeRpc: document.getElementById('active-rpc'),
  updatedAt: document.getElementById('updated-at'),
  tbody: document.querySelector('#task-table tbody'),
  table: document.getElementById('task-table'),
};

let allTasks = [];

function rpcUrlList() {
  const custom = els.rpcInput.value.trim();
  if (!custom) return DEFAULT_RPC_URLS;
  // A user-supplied endpoint is tried first, then we still fall back to the
  // public defaults so one bad custom URL doesn't take the whole page down.
  return [custom, ...DEFAULT_RPC_URLS.filter((u) => u !== custom)];
}

function setStatusMessage(text, kind = 'info') {
  els.statusMsg.textContent = text;
  els.statusMsg.className = `status-message ${kind}`;
  els.statusMsg.hidden = !text;
}

function populateStatusFilter() {
  for (let i = 0; i < STATUS_NAMES.length; i++) {
    const opt = document.createElement('option');
    opt.value = String(i);
    opt.textContent = STATUS_NAMES[i];
    els.statusFilter.appendChild(opt);
  }
}

function renderRows() {
  const filter = els.statusFilter.value;
  const rows = filter === 'all' ? allTasks : allTasks.filter((t) => String(t.status) === filter);

  els.tbody.textContent = '';
  for (const task of rows) {
    const tr = document.createElement('tr');
    tr.className = task.status === 1 ? 'row-open' : '';

    const deadline = formatDeadline(task.deadline);

    tr.innerHTML = `
      <td>${task.id}</td>
      <td><span class="badge status-${task.status}">${statusName(task.status)}</span></td>
      <td>${formatUsdc(task.amount)} USDC</td>
      <td><span title="${deadline.utc}">${deadline.utc}</span><br><small>${deadline.relative}</small></td>
      <td><a href="${basescanAddressUrl(task.poster)}" target="_blank" rel="noopener">${shortHex(task.poster)}</a></td>
      <td>${task.worker === '0x0000000000000000000000000000000000000000'
        ? '—'
        : `<a href="${basescanAddressUrl(task.worker)}" target="_blank" rel="noopener">${shortHex(task.worker)}</a>`}</td>
      <td><span title="${task.specHash}">${shortHex(task.specHash)}</span></td>
      <td><a href="${basescanAddressUrl(CONTRACT_ADDRESS)}" target="_blank" rel="noopener">BaseScan ↗</a></td>
    `;
    els.tbody.appendChild(tr);
  }

  els.table.setAttribute('aria-rowcount', String(rows.length));
}

async function loadTasks() {
  els.refresh.disabled = true;
  setStatusMessage('Loading tasks from Base mainnet…', 'info');
  try {
    const rpcUrls = rpcUrlList();

    const { url: usedUrl, results: head } = await rpcBatchWithFallback(rpcUrls, [
      { jsonrpc: '2.0', id: 'version', method: 'eth_call', params: [{ to: CONTRACT_ADDRESS, data: SELECTORS.VERSION }, 'latest'] },
      { jsonrpc: '2.0', id: 'nextTaskId', method: 'eth_call', params: [{ to: CONTRACT_ADDRESS, data: SELECTORS.nextTaskId }, 'latest'] },
    ]);

    const versionEntry = head.get('version');
    const nextIdEntry = head.get('nextTaskId');
    if (!versionEntry?.ok || !nextIdEntry?.ok) {
      throw new Error('Failed to read VERSION()/nextTaskId() from the contract.');
    }

    els.version.textContent = decodeString(versionEntry.result);
    els.activeRpc.textContent = usedUrl;

    const nextTaskId = decodeUint(nextIdEntry.result);
    const lastTaskId = nextTaskId - 1n;

    if (lastTaskId < 1n) {
      allTasks = [];
      renderRows();
      setStatusMessage('No tasks have been posted yet.', 'info');
      return;
    }

    const calls = [];
    for (let id = 1n; id <= lastTaskId; id++) {
      calls.push({
        jsonrpc: '2.0',
        id: Number(id),
        method: 'eth_call',
        params: [{ to: CONTRACT_ADDRESS, data: encodeGetTaskCall(id) }, 'latest'],
      });
    }

    const { results: taskResults } = await rpcBatchWithFallback([usedUrl, ...rpcUrls], calls);

    const tasks = [];
    const errors = [];
    for (let id = 1n; id <= lastTaskId; id++) {
      const entry = taskResults.get(Number(id));
      if (!entry?.ok) {
        errors.push(Number(id));
        continue;
      }
      tasks.push({ id: Number(id), ...decodeTask(entry.result) });
    }

    allTasks = tasks;
    renderRows();
    els.updatedAt.textContent = new Date().toISOString().replace('.000Z', 'Z');

    if (errors.length > 0) {
      setStatusMessage(`Loaded ${tasks.length} task(s). Failed to load task id(s): ${errors.join(', ')}.`, 'warn');
    } else {
      setStatusMessage(`Loaded ${tasks.length} task(s) from ${usedUrl}.`, 'success');
    }
  } catch (err) {
    setStatusMessage(`Could not load tasks: ${err.message ?? err}. Check the RPC URL and try again.`, 'error');
  } finally {
    els.refresh.disabled = false;
  }
}

function init() {
  els.contractAddr.textContent = CONTRACT_ADDRESS;
  els.contractLink.href = basescanAddressUrl(CONTRACT_ADDRESS);
  document.getElementById('chain-id').textContent = CHAIN_ID;
  els.rpcInput.value = DEFAULT_RPC_URLS[0];
  populateStatusFilter();

  els.resetRpc.addEventListener('click', () => {
    els.rpcInput.value = DEFAULT_RPC_URLS[0];
    loadTasks();
  });
  els.refresh.addEventListener('click', loadTasks);
  els.statusFilter.addEventListener('change', renderRows);

  loadTasks();
}

init();
