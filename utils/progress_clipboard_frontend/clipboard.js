let tableText = '';
const copyButton = document.getElementById('copy');
const status = document.getElementById('status');
const fallback = document.getElementById('fallback');
function send(type, extra = {}) {
  window.parent.postMessage({isStreamlitMessage: true, type, ...extra}, '*');
}
function resize() { send('streamlit:setFrameHeight', {height: document.body.scrollHeight + 8}); }
window.addEventListener('message', event => {
  if (event.source !== window.parent || event.data?.type !== 'streamlit:render') return;
  const text = event.data.args?.text;
  if (typeof text !== 'string') return;
  if (text !== tableText) {
    tableText = text;
    status.textContent = '';
    fallback.hidden = true;
  }
  copyButton.disabled = false;
  document.body.style.setProperty('--text', event.data.theme?.textColor || '#333');
  resize();
});
copyButton.addEventListener('click', async () => {
  const text = tableText;
  fallback.hidden = true;
  try {
    await navigator.clipboard.writeText(text);
    status.textContent = 'Copied.';
  } catch (_) {
    fallback.value = text;
    fallback.hidden = false;
    fallback.focus();
    fallback.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch (_) { /* Manual fallback below. */ }
    if (copied) {
      fallback.hidden = true;
      status.textContent = 'Copied.';
      copyButton.focus();
    } else {
      status.textContent = 'Press Ctrl+C (or Command+C) to copy the selected table.';
    }
  }
  resize();
});
send('streamlit:componentReady', {apiVersion: 1});
resize();
