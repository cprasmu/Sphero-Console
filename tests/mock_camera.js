// Fake webcam: renders the simulated robot (window.__bot, cm) onto a perspective floor.
(() => {
  // "true" camera: floor cm -> pixels (a perspective homography the app has to discover)
  const HT = [[3.0, 0.55, 600], [0.12, -1.9, 470], [0.00012, 0.0016, 1]];
  const proj = (x, y) => { const w = HT[2][0]*x + HT[2][1]*y + HT[2][2]; return [(HT[0][0]*x + HT[0][1]*y + HT[0][2]) / w, (HT[1][0]*x + HT[1][1]*y + HT[1][2]) / w, w]; };
  window.__camProj = proj;
  const c = document.createElement('canvas'); c.width = 1280; c.height = 720; const g = c.getContext('2d');
  const ledRGB = () => { const L = (window.__bot && __bot.leds) || []; for (let i = L.length - 1; i >= 0; i--) { const d = L[i].split(',').map(Number); if (d[1] === 14) return d.slice(2, 5); } return [40, 40, 60]; };
  function draw() {
    const gr = g.createLinearGradient(0, 0, 0, 720); gr.addColorStop(0, '#3b3428'); gr.addColorStop(1, '#6b5d48');
    g.fillStyle = gr; g.fillRect(0, 0, 1280, 720);
    // rug + floor grid lines in perspective (texture), a box, an orange toy, a tiny magenta sticker
    g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 1;
    for (let x = -150; x <= 150; x += 25) { g.beginPath(); for (let y = -100; y <= 220; y += 10) { const [u, v] = proj(x, y); y === -100 ? g.moveTo(u, v) : g.lineTo(u, v); } g.stroke(); }
    const poly = (pts, col) => { g.fillStyle = col; g.beginPath(); pts.forEach(([x, y], i) => { const [u, v] = proj(x, y); i ? g.lineTo(u, v) : g.moveTo(u, v); }); g.fill(); };
    poly([[-140, 120], [-90, 120], [-90, 170], [-140, 170]], '#2a3a55');
    g.fillStyle = '#e07a2a'; g.beginPath(); g.arc(1050, 600, 18, 0, 7); g.fill();            // orange toy (different hue)
    if (window.__toy) { const [tu, tv, tw] = proj(__toy.x, __toy.y); g.fillStyle = '#2ecc40'; g.beginPath(); g.ellipse(tu, tv, 22 / tw, 14 / tw, 0, 0, 7); g.fill(); }   // a green card on the floor (follow-me target)
    g.fillStyle = '#ff2aff'; g.fillRect(200, 140, 3, 3);                                    // tiny magenta sticker (decoy)
    // the ball, lit in its LED colour
    const B = window.__bot || { x: 0, y: 0 }; const off = window.__camOff || [0, 0]; const [u, v, w] = proj(B.x + off[0], B.y + off[1]); const r = 26 / w;
    const [lr, lg, lb] = ledRGB();
    g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.ellipse(u + 3, v + r * 0.8, r * 1.1, r * 0.45, 0, 0, 7); g.fill();
    const rg = g.createRadialGradient(u - r * .3, v - r * .3, 1, u, v, r);
    rg.addColorStop(0, '#ffffff'); rg.addColorStop(0.35, `rgb(${lr},${lg},${lb})`); rg.addColorStop(1, `rgb(${lr * .55 | 0},${lg * .55 | 0},${lb * .55 | 0})`);
    g.fillStyle = rg; g.beginPath(); g.arc(u, v, r, 0, 7); g.fill();
    // sensor noise
    const id = g.getImageData(0, 0, 1280, 720), d = id.data;
    for (let i = 0; i < d.length; i += 4 * 7) { const n = (Math.random() - 0.5) * 18; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
    g.putImageData(id, 0, 0);
  }
  setInterval(draw, 33); draw();
  const fakeStream = () => { const s = c.captureStream(30); const t = s.getVideoTracks()[0]; Object.defineProperty(t, 'label', { value: 'Logitech HD Webcam (simulated)' }); return s; };
  if (!navigator.mediaDevices) Object.defineProperty(navigator, 'mediaDevices', { value: {} });
  navigator.mediaDevices.getUserMedia = async () => fakeStream();
  navigator.mediaDevices.enumerateDevices = async () => [{ kind: 'videoinput', deviceId: 'sim-logitech', label: 'Logitech HD Webcam (simulated)', groupId: 'g' }];
})();
