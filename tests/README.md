# Tests

`smoke_test.py` opens the real `index.html` in headless Chrome and swaps the hardware for simulations:

- **`mock_bluetooth.js`** replaces `navigator.bluetooth` with a fake Sphero Mini. It decodes the real packets, answers commands, streams sensor data and runs simple physics (speed, heading, slip, walls, a box to bump into). Optional knobs:
  - `window.__walls = [xMin, xMax, yMin, yMax]` sets the room size.
  - `__bot.hOff` scrambles which way the robot faces.
- **`mock_camera.js`** replaces the webcam. A canvas draws the fake ball, lit in its LED colour, on a floor seen in perspective, plus some decoys. Set `window.__toy = { x, y }` to put a green card on the floor.

```bash
pip install playwright
python3 -m playwright install chromium
python3 tests/smoke_test.py                  # run the checks (exit code 0 = all passed)
python3 tests/smoke_test.py --headed         # watch it in a browser window
python3 tests/smoke_test.py --screenshots    # also refresh docs/images
python3 tests/smoke_test.py --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

The test serves the repository itself on a random local port, so there's nothing else to start. It takes about two minutes.
