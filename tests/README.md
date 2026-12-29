# Tests

`smoke_test.py` opens the real `index.html` in headless Chrome and swaps the hardware for simulations:

- **`mock_bluetooth.js`** replaces `navigator.bluetooth` with a fake Sphero Mini. It decodes the real packets, answers commands, streams sensor data and runs simple physics (speed, heading, slip, walls, a box to bump into). Optional knobs:
  - `window.__walls = [xMin, xMax, yMin, yMax]` sets the room size.
  - `__bot.hOff` scrambles which way the robot faces.
- **Two fake robots:** the first Connect gives robot A (`__bot` / `__bots[0]`), "Connect another" gives robot B (`__bots[1]`). `window.__pick = 0` makes the chooser return robot A again.
- **`mock_gamepad.js`** replaces the Xbox controller (Chrome's standard layout). Use `__pad.connect()`, `__pad.set('RT', 1)`, `await __pad.tap('A')`, `__pad.stick('L', x, y)`. Rumble effects are recorded in `__pad.pad.effects`.
- **`mock_camera.js`** replaces the webcam. A canvas draws the fake ball, lit in its LED colour, on a floor seen in perspective, plus some decoys. Set `window.__toy = { x, y }` to put a green card on the floor.

```bash
pip install playwright
python3 -m playwright install chromium
python3 tests/smoke_test.py                  # run the checks (exit code 0 = all passed)
python3 tests/gamepad_test.py                # the Xbox controller features (B01-B09)
python3 tests/gamepad_camera_test.py         # controller + camera: camera director and curling throws (B10-B11)
python3 tests/multi_robot_test.py            # two robots in one page (B47)
python3 tests/controllers_test.py            # input layer, two controllers and the Controllers card (B48)
python3 tests/agent_robots_test.py           # Claude's robot parameter (B13)
python3 tests/bumper_test.py                 # bumper cars (B14)
python3 tests/held_ball_test.py              # held ball steers the other; header, Sleep and Disconnect with two robots (B41)
python3 tests/smoke_test.py --headed         # watch it in a browser window
python3 tests/smoke_test.py --screenshots    # also refresh docs/images
python3 tests/smoke_test.py --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

The test serves the repository itself on a random local port, so there's nothing else to start. It takes about two minutes.
