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
    navigate() {
      current.anchor.isConnected = false;
      current = panel();
      for (const observer of observers) observer.cb();
      flush();
    },
  };
}
const h = harness();
assert.equal(h.anchor.dataset.calculatorOpen, 'false');
h.control('launcher').fire('click');
assert.equal(h.anchor.dataset.calculatorOpen, 'true');
assert.equal(h.control('drag').focused, true);
const start = h.anchor.getBoundingClientRect();
h.control('drag').fire('pointerdown', {button: 0, pointerId: 1, clientX: start.left + 20, clientY: start.top + 20, preventDefault() {}});
h.control('drag').fire('pointermove', {pointerId: 1, clientX: 220, clientY: 100});
h.control('drag').fire('pointerup');
assert.equal(h.anchor.style.left, '200px');
assert.equal(h.anchor.style.top, '80px');
assert.equal(JSON.parse(h.values.get(STORAGE)).x, 200);
h.navigate();
assert.equal(h.anchor.dataset.calculatorOpen, 'true');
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
assert.equal(h.anchor.style.top, '150px');
assert.equal(h.host.__physicsCalculatorPanel.state.x, null);
// Storage failures do not disable the controls.
const noStorage = harness(true);
noStorage.control('launcher').fire('click');
noStorage.control('reset').fire('click');
assert.equal(noStorage.anchor.dataset.calculatorOpen, 'true');
console.log('Calculator panel passed: dragging, keyboard movement, navigation, remount cleanup, minimize, reset, viewport bounds and unavailable storage.');
