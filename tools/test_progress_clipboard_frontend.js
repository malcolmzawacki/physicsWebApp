// Exercise the shipped clipboard handler without browser permissions or real clipboard access.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require.resolve('../utils/progress_clipboard_frontend/clipboard.js'), 'utf8');
function client({fail = false, legacyCopy = false} = {}) {
  const handlers = {}, messages = [], copied = [], styles = {};
  const button = {addEventListener: (type, callback) => {handlers[type] = callback;}, focus() {}};
  const status = {textContent: ''};
  const fallback = {hidden: true, value: '', focus() {}, select() {this.selected = true;}};
  const parent = {postMessage: message => messages.push(message)};
  const window = {parent, addEventListener: (type, callback) => {handlers[type] = callback;}};
  const document = {getElementById: id => ({copy: button, status, fallback})[id],
    execCommand: command => {assert.equal(command, 'copy'); return legacyCopy;},
    body: {scrollHeight: 50, style: {setProperty: (key, value) => {styles[key] = value;}}}};
  const navigator = {clipboard: {writeText: async text => {if (fail) throw Error('denied'); copied.push(text);}}};
  vm.runInNewContext(source, {window, document, navigator});
  return {copied, status, fallback, styles, messages,
    render(text, theme = 'light') {handlers.message({source: parent, data: {type: 'streamlit:render', args: {text},
      theme: {textColor: theme === 'dark' ? '#fff' : '#000'}}});},
    click: () => handlers.click()};
}
(async () => {
  const text = 'Date/time\tUnit\tActivity\n2026-12-01\tKinematics\tProjectiles\n';
  const app = client();
  app.render(text, 'light'); await app.click();
  app.render(text, 'dark'); await app.click();
  assert.deepEqual(app.copied, [text, text], 'the theme must not alter clipboard data');
  assert.equal(app.status.textContent, 'Copied.');
  assert.equal(app.styles['--text'], '#fff');
  app.render(text + 'Updated\n'); await app.click();
  assert.equal(app.copied.at(-1), text + 'Updated\n', 'copy the latest table after a rerun');
  const manual = client({fail: true});
  manual.render(text); await manual.click();
  assert.equal(manual.fallback.value, text);
  assert.equal(manual.fallback.hidden, false);
  assert.equal(manual.fallback.selected, true);
  assert.match(manual.status.textContent, /Ctrl\+C/);
  const legacy = client({fail: true, legacyCopy: true});
  legacy.render(text); await legacy.click();
  assert.equal(legacy.fallback.hidden, true);
  assert.equal(legacy.status.textContent, 'Copied.');
  console.log('Clipboard: theme-independent text, updated data, legacy copy and manual permission fallback passed.');
})().catch(error => {console.error(error); process.exitCode = 1;});
