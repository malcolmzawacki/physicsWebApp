/* Only presentation lives here. Arithmetic and history remain in Python.
 * Streamlit 1.49 renders HTML components in same-origin iframes. The controller
 * touches only our keyed container and toolbar, never Streamlit widget internals.
 */
(function () {
  "use strict";
  const STORAGE = "physics-practice.calculator-panel.v1";
  function clampPosition(x, y, width, height, viewportWidth, viewportHeight) {
    const left = 8, top = Math.min(64, Math.max(8, viewportHeight - height - 8));
    return {
      x: Math.max(left, Math.min(x, Math.max(left, viewportWidth - width - 8))),
      y: Math.max(top, Math.min(y, Math.max(top, viewportHeight - height - 8))),
    };
  }
  function readState(storage) {
    try {
      const value = JSON.parse(storage.getItem(STORAGE));
      if (value && typeof value.open === "boolean" &&
          (value.x === null || Number.isFinite(value.x)) &&
          (value.y === null || Number.isFinite(value.y))) return value;
    } catch (_) { /* Storage may be blocked; movement still works. */ }
    return {open: false, x: null, y: null};
  }
  if (typeof module !== "undefined") module.exports = {clampPosition, readState, STORAGE};
  if (typeof window === "undefined") return;

  const host = window.parent, doc = host.document;
  // The HTML iframe can remount after any calculation. Keep just one controller.
  const previous = host.__physicsCalculatorPanel;
  let state;
  if (previous) { state = previous.state; previous.destroy(); }
  else {
    try { state = readState(host.sessionStorage); }
    catch (_) { state = {open: false, x: null, y: null}; }
  }
  let anchor, handle, launcher, drag = null, frame = null, resizeObserver;
  let bindings = new host.AbortController();
  const lifecycle = new host.AbortController();
  function save() {
    try { host.sessionStorage.setItem(STORAGE, JSON.stringify(state)); } catch (_) { }
  }
  function viewport() {
    const v = host.visualViewport;
    return {width: v ? v.width : host.innerWidth, height: v ? v.height : host.innerHeight,
            x: v ? v.offsetLeft : 0, y: v ? v.offsetTop : 0};
  }
  function position() {
    if (!anchor?.isConnected) return;
    const view = viewport(), rect = anchor.getBoundingClientRect();
    const next = clampPosition(state.x ?? view.width - rect.width - 24,
                               state.y ?? 72,
                               rect.width, rect.height, view.width, view.height);
    anchor.style.left = `${next.x + view.x}px`;
    anchor.style.top = `${next.y + view.y}px`;
    anchor.style.right = "auto";
    anchor.style.bottom = "auto";
    // Preserve the user's preferred position when the viewport shrinks temporarily.
  }
  function apply() {
    if (!anchor) return;
    anchor.dataset.calculatorOpen = String(state.open);
    launcher?.setAttribute("aria-expanded", String(state.open));
    position();
    // Reveal only after both visibility and coordinates have been restored.
    anchor.dataset.calculatorReady = "true";
    save();
  }
  function move(x, y) {
    const view = viewport(), rect = anchor.getBoundingClientRect();
    Object.assign(state, clampPosition(x - view.x, y - view.y, rect.width, rect.height,
                                      view.width, view.height));
    position();
  }
  function bind() {
    const next = doc.querySelector(".st-key-physics_calculator_anchor");
    const nextHandle = next?.querySelector(".calculator-drag");
    const nextLauncher = next?.querySelector(".calculator-launcher");
    const nextMinimize = next?.querySelector(".calculator-minimize");
    const nextReset = next?.querySelector(".calculator-reset");
    if (!nextHandle || !nextLauncher || !nextMinimize || !nextReset ||
        (anchor === next && handle === nextHandle && launcher === nextLauncher)) return;
    bindings.abort();
    resizeObserver?.disconnect();
    bindings = new host.AbortController();
    anchor = next; handle = nextHandle;
    launcher = nextLauncher;
    const options = {signal: bindings.signal};
    const app = doc.querySelector('[data-testid="stApp"]');
    const colors = host.getComputedStyle(app || doc.body);
    // Streamlit's theme is applied to the page; use those colors on the overlay.
    anchor.style.setProperty("--calculator-background", colors.backgroundColor);
    anchor.style.setProperty("--calculator-text", colors.color);
    let suppressLauncherClick = false;
    launcher.addEventListener("click", event => {
      // Browsers send a click after pointerup, even after a drag. Keyboard
      // activation has detail=0 and must always remain available.
      const suppress = suppressLauncherClick && event.detail !== 0;
      suppressLauncherClick = false;
      if (suppress) {event.preventDefault(); return;}
      state.open = true; apply(); handle.focus();
    }, options);
    nextMinimize.addEventListener("click", () => {
      state.open = false; apply(); launcher.focus();
    }, options);
    nextReset.addEventListener("click", () => {
      state.x = state.y = null; apply();
    }, options);
    function attachMovement(control, isLauncher = false) {
      control.addEventListener("pointerdown", event => {
        if (event.button !== 0 || event.isPrimary === false) return;
        if (isLauncher) suppressLauncherClick = false;
        const rect = anchor.getBoundingClientRect();
        drag = {id: event.pointerId, control, moved: false,
                startX: event.clientX, startY: event.clientY,
                x: event.clientX - rect.left, y: event.clientY - rect.top};
        control.setPointerCapture(event.pointerId);
        if (!isLauncher) event.preventDefault();
        control.focus({preventScroll: true});
      }, options);
      control.addEventListener("pointermove", event => {
        if (drag?.id !== event.pointerId || drag.control !== control) return;
        if (!drag.moved && Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < 5) return;
        drag.moved = true;
        move(event.clientX - drag.x, event.clientY - drag.y);
      }, options);
      const endDrag = () => {
        if (!drag || drag.control !== control) return;
        if (isLauncher && drag.moved) suppressLauncherClick = true;
        drag = null;
        save();
      };
      control.addEventListener("pointerup", endDrag, options);
      control.addEventListener("pointercancel", endDrag, options);
      control.addEventListener("lostpointercapture", endDrag, options);
      control.addEventListener("keydown", event => {
        const direction = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[event.key];
        if (!direction) return;
        event.preventDefault();
        const rect = anchor.getBoundingClientRect(), step = event.shiftKey ? 40 : 10;
        move(rect.left + direction[0] * step, rect.top + direction[1] * step);
        save();
      }, options);
    }
    attachMovement(handle);
    attachMovement(launcher, true);
    resizeObserver = new host.ResizeObserver(position);
    resizeObserver.observe(anchor);
    apply();
  }
  // Navigation can replace the keyed container. Rebind only when our toolbar changes.
  const observer = new host.MutationObserver(() => {
    if (frame !== null) return;
    frame = host.requestAnimationFrame(() => {frame = null; bind();});
  });
  observer.observe(doc.body, {childList: true, subtree: true});
  host.addEventListener("resize", position, {signal: lifecycle.signal});
  host.visualViewport?.addEventListener("resize", position, {signal: lifecycle.signal});
  host.visualViewport?.addEventListener("scroll", position, {signal: lifecycle.signal});
  host.__physicsCalculatorPanel = {
    state,
    destroy() {
      observer.disconnect(); resizeObserver?.disconnect(); bindings.abort(); lifecycle.abort();
      if (frame !== null) host.cancelAnimationFrame(frame);
    },
  };
  bind();
})();
