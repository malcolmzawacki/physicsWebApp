// Component-v1 protocol, entirely local: no external scripts or network storage.
const KEY = 'physics-practice.progress.v1';
const CODE_KEY = 'physics-practice.code.v1';
const statusElement = document.getElementById('status');
const clearButton = document.getElementById('clear');
const codeButton = document.getElementById('delete-code');
const cancelButton = document.getElementById('cancel');
const warning = document.getElementById('warning');
let args = null, queue = Promise.resolve(), lastSent = '', volatileSnapshot = null;
function send(type, fields) {
  window.parent.postMessage({isStreamlitMessage:true, type, ...fields}, '*');
}
function resize() { send('streamlit:setFrameHeight', {height:document.body.scrollHeight}); }
function newCode() {
  // Rejection sampling avoids biased decimal digits; this is a label, not a login.
  let digits = '';
  while (digits.length < 16) {
    for (const byte of crypto.getRandomValues(new Uint8Array(24))) {
      if (byte < 250 && digits.length < 16) digits += byte % 10;
    }
  }
  return digits.match(/.{4}/g).join('-');
}
function fresh(code = newCode()) {
  return {version:1, generation:crypto.randomUUID(), code,
          expires_at:args.progress_window.end, history:[]};
}
function identity(legacyCode) {
  const stored = localStorage.getItem(CODE_KEY);
  if (/^\d{4}(-\d{4}){3}$/.test(stored)) return stored;
  // Preserve codes from the first implementation, including expired snapshots.
  const code = /^\d{4}(-\d{4}){3}$/.test(legacyCode) ? legacyCode : newCode();
  localStorage.setItem(CODE_KEY, code);
  return code;
}
function valid(value) {
  return value && value.version === 1 && typeof value.generation === 'string' &&
    value.generation.length > 0 &&
    /^\d{4}(-\d{4}){3}$/.test(value.code) && Number.isFinite(value.expires_at) &&
    Array.isArray(value.history) &&
    new Set(value.history.map(row => row?._record_id)).size === value.history.length &&
    value.history.every(row => row && typeof row._record_id === 'string' && row._record_id.length > 0 &&
      typeof row.Activity === 'string' && ['Correct','Incorrect'].includes(row.Result) &&
      (!Object.hasOwn(row, 'Problem type') || typeof row['Problem type'] === 'string') &&
      (!Object.hasOwn(row, 'Unit') || typeof row.Unit === 'string') &&
      (!Object.hasOwn(row, 'Question ID') || (typeof row['Question ID'] === 'string' && row['Question ID'].length > 0)) &&
      ['Started at', 'Checked at'].every(field => !Object.hasOwn(row, field) || (typeof row[field] === 'string' &&
        /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|[+-]\d{2}:\d{2})$/.test(row[field]) &&
        Number.isFinite(Date.parse(row[field])))) &&
      typeof row.Date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(row.Date) &&
      typeof row.Difficulty === 'string' && typeof row.Explanation === 'string' &&
      ['Question', 'Your answer', 'Correct answer'].every(key => Object.hasOwn(row, key)) &&
      Array.isArray(row.Equations) && row.Equations.every(equation => typeof equation === 'string') &&
      row.Diagrams && typeof row.Diagrams === 'object' && !Array.isArray(row.Diagrams) &&
      Object.values(row.Diagrams).every(image => typeof image === 'string' &&
        /^data:image\/png;base64,[A-Za-z0-9+/]*={0,2}$/.test(image)));
}
function inWindow(row) {
  const {start, end} = args.progress_window;
  const checked = Date.parse(row['Checked at']);
  return checked >= start && checked < end;
}
function read() {
  const raw = localStorage.getItem(KEY);
  let value = null;
  try {
    value = JSON.parse(raw);
  } catch (_) { /* Replace unreadable progress without losing the separate code. */ }
  const code = identity(value?.code);
  if (!valid(value)) return fresh(code);
  value.code = code;
  const period = args.progress_window;
  if (value.expires_at <= period.start) return fresh(code);
  if (value.starts_at !== period.start || value.expires_at !== period.end) {
    // A sleeping tab may receive a storage event before its next server poll.
    // Never move another tab's newer school day backwards.
    if (value.starts_at >= period.end) return null;
    // Migrate rolling deadlines without dropping work already done today.
    value.history = value.history.filter(row => row['Checked at'] ? inWindow(row) :
      row.Date >= period.date && value.expires_at > Date.now());
    value.expires_at = period.end;
    value.generation = crypto.randomUUID();
  }
  return value;
}
function publish(snapshot, saved) {
  // The server already owns its locally checked answers. Upload only records
  // learned from browser restoration/another tab, not every previous diagram.
  // A new connection or generation still receives a complete snapshot.
  const delta = args.snapshot?.generation === snapshot.generation && Array.isArray(args.known_record_ids);
  const known = new Set(delta ? args.known_record_ids : []);
  const value = {snapshot:{...snapshot, history:snapshot.history.filter(row => !known.has(row._record_id))},
    record_ids:snapshot.history.map(row => row._record_id), delta, saved};
  const encoded = JSON.stringify(value);
  if (encoded !== lastSent) {
    lastSent = encoded;
    send('streamlit:setComponentValue', {value, dataType:'json'});
  }
  statusElement.textContent = saved
    ? `Progress saved on this browser until ${new Date(snapshot.expires_at).toLocaleString('en-US', {timeZone:'America/New_York', timeZoneName:'short'})}.`
    : 'Progress and code are not being saved in this browser. They remain available in this open session. Browser storage may be blocked or full.';
  resize();
}
async function synchronize(action) {
  if (!args) return;
  // Serialize read/merge/write across tabs. Chromium supports Web Locks.
  const update = () => {
    let snapshot, saved = true;
    try {
      snapshot = read();
    }
    catch (_) { saved = false; snapshot = volatileSnapshot || (args.snapshot ? {...args.snapshot, history:[]} : fresh()); }
    if (!snapshot) return;
    const period = args.progress_window;
    if (action === 'clear' || snapshot.expires_at <= period.start) snapshot = fresh(snapshot.code);
    snapshot.starts_at = period.start;
    if (action === 'code') {
      snapshot.code = newCode();
      try { localStorage.setItem(CODE_KEY, snapshot.code); }
      catch (_) { saved = false; }
    }
    const same = !args.snapshot || args.snapshot.generation === snapshot.generation;
    const rollover = args.snapshot && args.snapshot.expires_at <= period.start;
    if (action !== 'clear' && (same || rollover)) {
      const ids = new Set(snapshot.history.map(row => row._record_id));
      for (const row of args.history || []) {
        if (!same && !inWindow(row)) continue;
        if (!ids.has(row._record_id)) { snapshot.history.push(row); ids.add(row._record_id); }
      }
    }
    try {
      const encoded = JSON.stringify(snapshot);
      if (localStorage.getItem(KEY) !== encoded) localStorage.setItem(KEY, encoded);
    }
    catch (_) { saved = false; }
    volatileSnapshot = snapshot;
    publish(snapshot, saved);
  };
  if (navigator.locks) await navigator.locks.request(KEY, update);
  else update();
}
function schedule(action) {
  queue = queue.then(() => synchronize(action)).catch(() => {
    statusElement.textContent = 'Browser saving is unavailable. This session still works.';
    resize();
  });
}
window.addEventListener('message', event => {
  if (event.source !== window.parent || event.data?.type !== 'streamlit:render') return;
  args = event.data.args;
  const theme = event.data.theme;
  if (theme?.textColor) document.body.style.setProperty('--text', theme.textColor);
  schedule();
});
window.addEventListener('storage', event => {
  if (event.key === KEY || event.key === CODE_KEY || event.key === null) schedule();
});
function confirmAction(action) {
  clearButton.hidden = action === 'code';
  codeButton.hidden = action === 'clear';
  cancelButton.hidden = !action;
  warning.hidden = !action;
  warning.textContent = action === 'code'
    ? 'Your old code cannot be recovered. Saved progress will appear under a new code.'
    : 'This removes saved answers, diagrams and stars. Your code will stay the same.';
  clearButton.textContent = action === 'clear' ? 'Yes, clear progress' : 'Clear progress';
  codeButton.textContent = action === 'code' ? 'Yes, replace code' : 'Delete code';
  resize();
}
function choose(action) {
  if (cancelButton.hidden) return confirmAction(action);
  confirmAction(null);
  schedule(action);
}
clearButton.addEventListener('click', () => choose('clear'));
codeButton.addEventListener('click', () => choose('code'));
cancelButton.addEventListener('click', () => confirmAction(null));
send('streamlit:componentReady', {apiVersion:1});
resize();
