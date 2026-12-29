/* Fake Xbox controllers for the tests (Chrome "standard" gamepad layout).
   In the page:  __pad.connect(), __pad.set('A', 1), await __pad.tap('RB'), __pad.stick('L', x, y), __pad.reset(), __pad.pad.effects (rumbles)
   A second controller (gamepad index 1) is __pad2, with the same calls. */
(() => {
  const names = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'VIEW', 'MENU', 'L3', 'R3', 'UP', 'DOWN', 'LEFT', 'RIGHT', 'XBOX'];
  const make = index => {
    const pad = {
      id: 'Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)', index, connected: false, mapping: 'standard', timestamp: 0,
      axes: [0, 0, 0, 0], buttons: names.map(() => ({ pressed: false, touched: false, value: 0 })), effects: [],
      vibrationActuator: { type: 'dual-rumble', effects: ['dual-rumble'],
        playEffect(type, params) { pad.effects.push({ type, ...params, t: Math.round(performance.now()) }); return Promise.resolve('complete'); },
        reset() { return Promise.resolve('complete'); } },
    };
    return {
      pad, names,
      connect() { pad.connected = true; window.dispatchEvent(new Event('gamepadconnected')); },
      disconnect() { pad.connected = false; window.dispatchEvent(new Event('gamepaddisconnected')); },
      set(name, v) { const b = pad.buttons[names.indexOf(name)]; b.value = v; b.pressed = v > 0.5; b.touched = v > 0; pad.timestamp = performance.now(); },
      async tap(name, ms = 120) { this.set(name, 1); await new Promise(r => setTimeout(r, ms)); this.set(name, 0); await new Promise(r => setTimeout(r, 60)); },
      stick(side, x, y) { const i = side === 'L' ? 0 : 2; pad.axes[i] = x; pad.axes[i + 1] = y; pad.timestamp = performance.now(); },
      reset() { pad.axes = [0, 0, 0, 0]; pad.buttons.forEach(b => { b.pressed = false; b.touched = false; b.value = 0; }); },
    };
  };
  window.__pad = make(0); window.__pad2 = make(1);
  navigator.getGamepads = () => [__pad.pad.connected ? __pad.pad : null, __pad2.pad.connected ? __pad2.pad : null, null, null];
})();
