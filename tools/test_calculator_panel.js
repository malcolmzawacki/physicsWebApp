// Run the actual controller with simulated navigation, pointer input and viewport changes.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {clampPosition, readState, STORAGE} = require('../utils/calculator_panel.js');
const source = fs.readFileSync(require.resolve('../utils/calculator_panel.js'), 'utf8');

assert.deepEqual(clampPosition(-200, -300, 350, 550, 1280, 720), {x: 8, y: 64});
assert.deepEqual(clampPosition(2000, 2000, 350, 550, 1280, 720), {x: 922, y: 162});
assert.deepEqual(clampPosition(2000, 2000, 304, 400, 320, 480), {x: 8, y: 72});
assert.deepEqual(readState({getItem: () => '{bad'}), {open: false, x: null, y: null});
assert.deepEqual(readState({getItem: () => '{"open":true,"x":"200","y":null}'}), {open: false, x: null, y: null});
assert.deepEqual(readState({getItem: () => {throw Error('blocked');}}), {open: false, x: null, y: null});

function target() {
  const events = new Map();
  return {
    events, attrs: {},
    addEventListener(type, callback, options = {}) {
      if (!events.has(type)) events.set(type, new Set());
      events.get(type).add(callback);
      options.signal?.addEventListener('abort', () => events.get(type).delete(callback), {once: true});
    },
    fire(type, event = {}) { for (const cb of [...(events.get(type) || [])]) cb(event); },
    setAttribute(key, value) { this.attrs[key] = value; },
    focus() { this.focused = true; },
    setPointerCapture() {},
  };
}
function harness(blocked = false) {
  const values = new Map(), observers = new Set(), resizers = new Set(), frames = [];
  const storage = {getItem: k => values.get(k) || null, setItem(k, v) {
    if (blocked) throw Error('blocked'); values.set(k, v);
  }};
  const host = Object.assign(target(), {
    innerWidth: 1280, innerHeight: 720, sessionStorage: storage, AbortController,
    requestAnimationFrame(cb) { frames.push(cb); return frames.length; },
    cancelAnimationFrame() {},
    getComputedStyle: () => ({backgroundColor: 'rgb(14, 17, 23)', color: 'white'}),
    MutationObserver: class {
      constructor(cb) {this.cb = cb;}
      observe() {observers.add(this);}
      disconnect() {observers.delete(this);}
    },
    ResizeObserver: class {
      constructor(cb) {this.cb = cb;}
      observe() {resizers.add(this);}
      disconnect() {resizers.delete(this);}
    },
  });
  function panel() {
    const controls = Object.fromEntries(['calculator-drag', 'calculator-launcher', 'calculator-minimize', 'calculator-reset'].map(k => ['.' + k, target()]));
    const anchor = {isConnected: true, dataset: {},
      style: {setProperty(k, v) {this[k] = v;}},
      querySelector: s => controls[s],
      getBoundingClientRect() {
        const open = this.dataset.calculatorOpen === 'true';
        return {left: parseFloat(this.style.left) || 0, top: parseFloat(this.style.top) || 0,
                width: open ? Math.min(350, host.innerWidth - 16) : 160,
                height: open ? Math.min(550, host.innerHeight - 80) : 40};
      },
    };
    // Readiness is the first-paint gate: record exactly what would be revealed.
    anchor.reveals = [];
    anchor.dataset = new Proxy({}, {set(data, key, value) {
      data[key] = value;
      if (key === 'calculatorReady' && value === 'true') {
        assert.ok(['true', 'false'].includes(data.calculatorOpen));
        assert.ok(Number.isFinite(parseFloat(anchor.style.left)));
        assert.ok(Number.isFinite(parseFloat(anchor.style.top)));
        anchor.reveals.push(data.calculatorOpen);
      }
      return true;
    }});
    return {anchor, controls};
  }
  let current = panel();
  host.document = {body: {}, querySelector: s => s === '.st-key-physics_calculator_anchor' ? current.anchor : {}};
  const context = vm.createContext({window: {parent: host}});
  const mount = () => vm.runInContext(source, context);
  const flush = () => { while (frames.length) frames.shift()(); };
  mount();
  return {host, values, observers, resizers, mount,
    get anchor() {return current.anchor;},
    control: name => current.controls['.calculator-' + name],
    navigate(beforeRestore = () => {}) {
      current.anchor.isConnected = false;
      current = panel();
      beforeRestore(current.anchor, current.controls);
      for (const observer of observers) observer.cb();
      flush();
    },
  };
}
const h = harness();
assert.equal(h.anchor.dataset.calculatorOpen, 'false');
assert.equal(h.anchor.dataset.calculatorReady, 'true');
assert.deepEqual(h.anchor.reveals, ['false']);
assert.equal(h.anchor.style.top, '72px');
assert.equal(h.anchor.style.left, '1096px');
h.control('launcher').fire('click');
assert.equal(h.anchor.dataset.calculatorOpen, 'true');
assert.equal(h.anchor.style.top, '72px');
assert.equal(h.control('drag').focused, true);
const start = h.anchor.getBoundingClientRect();
h.control('drag').fire('pointerdown', {button: 0, pointerId: 1, clientX: start.left + 20, clientY: start.top + 20, preventDefault() {}});
h.control('drag').fire('pointermove', {pointerId: 1, clientX: 220, clientY: 100});
h.control('drag').fire('pointerup');
assert.equal(h.anchor.style.left, '200px');
assert.equal(h.anchor.style.top, '80px');
assert.equal(JSON.parse(h.values.get(STORAGE)).x, 200);
h.navigate(anchor => assert.equal(anchor.dataset.calculatorReady, undefined));
assert.equal(h.anchor.dataset.calculatorOpen, 'true');
assert.equal(h.anchor.dataset.calculatorReady, 'true');
assert.deepEqual(h.anchor.reveals, ['true']);
assert.equal(h.anchor.style.left, '200px');
// Repeated calculation/iframe remounts must not accumulate observers/listeners.
h.mount(); h.mount();
assert.equal(h.observers.size, 1);
assert.equal(h.resizers.size, 1);
assert.equal(h.control('drag').events.get('keydown').size, 1);
h.control('drag').fire('keydown', {key: 'ArrowRight', shiftKey: true, preventDefault() {}});
assert.equal(h.anchor.style.left, '240px');
h.control('minimize').fire('click');
assert.equal(h.anchor.dataset.calculatorOpen, 'false');
assert.equal(h.control('launcher').focused, true);
// Closed navigation must restore the closed state before revealing the panel.
h.navigate(anchor => assert.equal(anchor.dataset.calculatorReady, undefined));
assert.equal(h.anchor.dataset.calculatorOpen, 'false');
assert.equal(h.anchor.dataset.calculatorReady, 'true');
assert.deepEqual(h.anchor.reveals, ['false']);
h.mount();
assert.equal(h.anchor.dataset.calculatorOpen, 'false');
h.control('launcher').fire('click');
assert.equal(h.anchor.style.left, '240px');
// A smaller screen clamps the panel; restoring it recovers the preferred location.
h.host.innerWidth = 320; h.host.innerHeight = 480; h.host.fire('resize');
assert.equal(h.anchor.style.left, '8px');
assert.equal(h.anchor.style.top, '72px');
h.host.innerWidth = 1280; h.host.innerHeight = 720; h.host.fire('resize');
assert.equal(h.anchor.style.left, '240px');
h.control('reset').fire('click');
assert.equal(h.anchor.style.left, '906px');
assert.equal(h.anchor.style.top, '72px');
assert.equal(h.host.__physicsCalculatorPanel.state.x, null);
// Storage failures do not disable the controls.
const noStorage = harness(true);
noStorage.control('launcher').fire('click');
noStorage.control('reset').fire('click');
assert.equal(noStorage.anchor.dataset.calculatorOpen, 'true');
// Streamlit may stream controls in separate updates. Wait until all are present.
const partial = harness();
let streamedControls;
partial.navigate((anchor, controls) => {
  streamedControls = controls;
  delete controls['.calculator-launcher'];
});
assert.equal(partial.anchor.dataset.calculatorReady, undefined);
assert.deepEqual(partial.anchor.reveals, []);
streamedControls['.calculator-launcher'] = target();
partial.mount();
assert.deepEqual(partial.anchor.reveals, ['false']);

// The collapsed launcher moves without opening; its resulting pointer click is
// consumed, but a later normal click or keyboard activation still opens it.
function dragLauncher(client, x, y, finish = 'pointerup') {
  const launcher = client.control('launcher'), rect = client.anchor.getBoundingClientRect();
  launcher.fire('pointerdown', {button: 0, pointerId: 2, clientX: rect.left + 20, clientY: rect.top + 20});
  launcher.fire('pointermove', {pointerId: 2, clientX: x + 20, clientY: y + 20});
  launcher.fire(finish);
}
const collapsed = harness();
dragLauncher(collapsed, 200, 100);
assert.equal(collapsed.anchor.style.left, '200px');
assert.equal(collapsed.anchor.style.top, '100px');
assert.equal(collapsed.anchor.dataset.calculatorOpen, 'false');
let prevented = false;
collapsed.control('launcher').fire('click', {detail: 1, preventDefault() {prevented = true;}});
assert.equal(prevented, true);
assert.equal(collapsed.anchor.dataset.calculatorOpen, 'false');
collapsed.navigate(); collapsed.mount();
assert.equal(collapsed.anchor.style.left, '200px');
assert.equal(collapsed.control('launcher').events.get('pointermove').size, 1);
// Small hand movement is a click, not a drag.
const rect = collapsed.anchor.getBoundingClientRect();
collapsed.control('launcher').fire('pointerdown', {button: 0, pointerId: 2, clientX: rect.left + 20, clientY: rect.top + 20});
collapsed.control('launcher').fire('pointermove', {pointerId: 2, clientX: rect.left + 22, clientY: rect.top + 21});
collapsed.control('launcher').fire('pointerup');
collapsed.control('launcher').fire('click', {detail: 1});
assert.equal(collapsed.anchor.dataset.calculatorOpen, 'true');
assert.equal(collapsed.anchor.style.left, '200px');
assert.equal(collapsed.anchor.style.top, '100px');
collapsed.control('minimize').fire('click');
collapsed.control('launcher').fire('keydown', {key: 'ArrowRight', preventDefault() {}});
assert.equal(collapsed.anchor.style.left, '210px');
assert.equal(collapsed.anchor.dataset.calculatorOpen, 'false');
dragLauncher(collapsed, 300, 100, 'pointercancel');
collapsed.control('launcher').fire('click', {detail: 0});
assert.equal(collapsed.anchor.dataset.calculatorOpen, 'true');
// Expanding near a screen edge clamps the larger panel into view. Minimizing
// recovers the button's preferred location instead of losing it off screen.
const edge = harness();
dragLauncher(edge, 1100, 600);
edge.control('launcher').fire('click', {detail: 1, preventDefault() {}});
edge.control('launcher').fire('pointerdown', {button: 0, pointerId: 3, clientX: 1120, clientY: 620});
edge.control('launcher').fire('pointerup');
edge.control('launcher').fire('click', {detail: 1});
assert.equal(edge.anchor.dataset.calculatorOpen, 'true');
assert.equal(edge.anchor.style.left, '922px');
assert.equal(edge.anchor.style.top, '162px');
edge.control('minimize').fire('click');
assert.equal(edge.anchor.style.left, '1100px');
assert.equal(edge.anchor.style.top, '600px');
console.log('Calculator panel passed: collapsed/open dragging, click threshold, post-drag click suppression, keyboard access, expansion bounds, state restoration, navigation and controller cleanup.');
