# Notes for Claude: Sphero Console

These are the working notes for this repository: how the code fits together, how to test and release it, and what we learned on a real robot. The README is the public front page. `docs/CLAUDE.md` is something else: it documents the page's control API (`window.spheroAgent`) for people. Personal setup details (the owner's robot, floor and camera) live in `CLAUDE.local.md`, which git ignores.

## What this is

A web app that drives and diagnoses a **Sphero Mini** over **Web Bluetooth** in Chrome, with an optional **webcam** (floor tracking, camera games, curling) and a control API so Claude, via the Claude in Chrome extension, can drive it.

- Live at **https://cprasmu.github.io/Sphero-Console/** (GitHub Pages: branch `main`, folder root, `.nojekyll`).
- Repository: https://github.com/cprasmu/Sphero-Console
- Current version: see `VERSION` (1.8, build 9). History is in `CHANGELOG.md`.

## Ground rules

- **One file, no dependencies, no build step.** The whole app is `index.html`: HTML, CSS and one `<script>`. Keep it that way, with no frameworks and no bundler. Check syntax after edits by extracting the script and running `node --check` on it.
- **Safety first.** STOP, the Space bar, the controller's B button and touching the drive pad must always stop everything, including scripts, games, the autopilot and Claude. Every speed > 0 goes through `sendDrive()`, which applies the boost and the fence and keep-in-view guard. Don't add another path to the motors.
  - The one exception is the controller's **Tank mode**, which sends raw motor power. It has its own guard (`padTankGuard`: predicts the position 0.4 s ahead from the measured velocity), `stopDrive()` turns it off, and `driveTick()` sends nothing while it's active.
- **Claude control is opt-in.** Every `spheroAgent` call that moves the robot calls `needAgent()`, which requires the "Allow Claude to control" tick. It resets on reload, deliberately.
- **The camera is optional.** Everything must still work with no camera. Camera features hide themselves or explain what's needed when the camera is off or uncalibrated.
- **User-facing text:** plain British English, short sentences, say what to do next. Log lines go through `log('INFO' | 'WARN' | 'ERR', text)`.
- **Test with the simulator** (below) before shipping. Run it twice if a check looks flaky.
- **New versions** are released through `scripts/bump-version.sh` + `scripts/build.sh` (below). The service worker's cache name **must** change with each build, or users keep the old offline copy.

## Repository layout

```
index.html               the app (≈4,100 lines)
sw.js                    service worker, network-first; cache name 'sphero-console-v<BUILD>'
manifest.webmanifest     PWA manifest (relative paths, so it works under /Sphero-Console/)
VERSION                  VERSION=… and BUILD=… (read by the scripts)
mac/                     launcher script, Info.plist template, icon → "Sphero Console.app"
skill/                   Claude skill (SKILL.md + README for the person) → sphero-mini-kit.skill
scripts/build.sh         dist/: Mac app, Mac zip, web zip, .skill
scripts/bump-version.sh  scripts/bump-version.sh 1.9 → VERSION, BUILD+1, sw.js cache name
scripts/serve.sh         python http.server on 127.0.0.1:8137
tests/                   smoke_test.py + mock_bluetooth.js + mock_camera.js
ci/tests.yml             GitHub Actions workflow; move to .github/workflows/ to enable
docs/                    CLAUDE.md (control API), PROTOCOL.md, images/
dist/                    build output (git-ignored)
```

## Map of index.html

The script's sections are marked with `/* ===` banners and `/* ---------- name ----------` sub-headings, so search for those. In order:

1. **Sphero Mini over Web Bluetooth:** byte helpers, `PacketParser`, the `Sphero` class (connect, anti-DoS unlock, `send`, `roll`, `setLEDs`, sensor and collision commands), `SENSORS` definitions, `LineChart`.
2. **App / UI:**
   - `$`, `store` (localStorage with the prefix `sphero.`)
   - `state` (`lastSample`, `mode`, `headingOffset`, `lastSent` …)
   - heading offset helpers, who-is-driving (`takeControl`, `releaseControl`, `stopAuto`, `MODE_NAMES`)
   - start-up boost (`boost`, `sendDrive`)
   - logging, connection, device info, power polling, link stats
   - sensor streaming (`onSensorPacket`: it tolerates stray wrong-size samples and only switches to raw fields after 25 in a row)
   - 3D orientation view, driving (pad, keys, gamepad), phone tilt, LEDs and reactions, motor test, collision, raw console
   - **Xbox / standard gamepad** (`/* ---------- Xbox / standard gamepad`), built from backlog B01–B09:
     - `pollGamepad()` runs every animation frame. It reads the first connected pad, edge-detects buttons (`ctl.prev`), and handles the buttons:
       - B stops (and holding it keeps the ball stopped)
       - LB precision (`padMax()`)
       - A confirm (`PAD_CONFIRM`: the open Play tab's main button)
       - X colour, D-pad ▲▼ speed, ◀▶ macros, View + ◀▶ record, View mode, Menu help
       - RB turbo, R3 set forward, LT quick-tap spin
     - Each controller is a `pc` in `ctl.pads` (by `gamepad.index`; see "Input layer" below). **Arcade** sets `pc.vec` (the vector path).
     - Right-stick aim (arcade) ends 900 ms after the stick is let go, or as soon as the left stick moves; then it calls `robotSetForward()`, like the Sphero app. Steering a robot that's aiming with the Aim slider does the same (`driveRobot`).
     - **Racing**, turbo, spins and right-stick aim set `pc.cmd = { speed, heading, manual, at }`. `driveRobot()` uses it instead of the vector and ignores it after 250 ms, so a hidden tab never keeps driving.
     - **Tank** sends `sphero.rawMotors` (see the safety exception above).
     - `padRumble(kind, target)` plays short `dual-rumble` effects on a controller, on the controllers driving a robot (robot A by default), or `'all'`. The hooks are collision, fences, coins, laps and best laps, off-track, and low battery.
     - Macros are two slots (`ctl.macro.slots.L/R`, stored as `pad.macros`) captured in `driveTick` and `stopDrive`.
     - The first controller's row is in the Drive card (`#padName`, `#padRow`, `#padStatus`); every controller is in the Controllers card (`#ctlCard`). The help overlay is `#padHelp`.
     - **Camera director (B10):** `director` (`on`, `zoom`, `px`/`py` pan in video pixels). `directorApply(view, w, h, vw, vh)` is applied after each camera view's own fit/zoom in `camDraw` (stored as `cam.view`, also used by `camViewToVideo`), `cgDraw` (`cg.view`) and `sightTick` (`sight.view`). While it's on, the right stick pans, D-pad ▲▼ zooms and R3 resets, instead of aim, speed and set forward. It's not available in Tank mode.
     - **Curling (B11):** `padCurlTurn()` is true on a human's turn. Then `cg.curl.padAim = { heading, power, chargeAt }`: the right stick turns the aim, holding A sweeps the power 50 → 230 → 50 every 1.6 s (with `padRumbleLevel(f)`), and releasing A calls `curlThrow`. `curlDraw` draws the aim arrow. `padConfirm` never stops a running camera game.
     - `spheroAgent.controller()` reports its state, including `director` and `curlingAim`.
3. **Shared helpers for automatic modes:** `autoDrive`, `abortableDelay`.
4. **Autopilot:** `runPath()`, a pure-pursuit controller.
   - Look-ahead 14 cm; `doneCm` (default 7).
   - Overshoot stop, stuck detection (4 s, or 1.5 s right after a fence block, reported as "edge of the camera picture" or "fence"), and a runaway guard.
   - Also here: map frame, pan and zoom, the obstacle map, explore, `calibrateSurface()`.
5. **Record & replay**, the **tilt game**, the **script runner** (`run(code)` sandbox: roll, driveTo, driveShape and so on).
6. **Camera (optional):**
   - 3×3 maths and `fitHomography` (normalized DLT), `inv3`, `applyH`.
   - Camera on/off, tracking: `camProcess` uses an HSV mask and connected blobs, preferring the blob near the last detection so a reflection can't make the ball "jump". A real jump is accepted after 5 frames.
   - Camera view drawing.
   - `calibrateCamera`: 9 spots, leave-one-out outlier rejection, saves `cam.H`, `cam.calPts`, `cam.calPairs`.
7. **Driving with the camera:**
   - Steer by camera: `fuse`, a camera-minus-locator offset, latency-matched (`lagMs` 90) with EMA 0.2.
   - `posRaw()`, `pixelToRaw` (picture → floor; `applyH(cam.H, x, y)` goes the other way).
   - Click to go: `driveToRaw` and `preciseArrive` (up to 2 corrective hops, 3 cm).
   - Route drawing.
   - Fences: `fences.list` and `fenceBlocks(heading, speed)`, which looks ahead `6 + speed*0.1` cm with a 50 ms watchdog tick.
   - Keep the ball in view: `viewGuard`, `viewPenalty`; the picture edge minus a margin acts as a fence.
   - `autoAim()`.
8. **Camera games:** the `cg` object; coin collector, race track (gates, laps, ghost, autopilot lap), follow me (`cgFindBlob` on a second hue), and curling (`cg.curl`, `curlThrow`, `curlStartGame`, `CURL_BURST = 1300` ms, `curlPower(len) = 50 + 1.6 × drag cm`). Also `cgDraw` and `cgTick`.
9. **Claude drives by sight:** `sight`, `sightScan` (coloured objects), `sightTick` (the full-window "What Claude sees" overlay with a floor grid), `sightReport`, `sightGoTo`, `userToRaw`, `mapToPixel`, `pixelToMap`.
10. **Remote control by Claude:** `window.spheroAgent`. Its `help()` text lists every call.
   - **Robot parameter (B13):** calls take an optional last argument resolved by `agentRobot(which)` (`'a'`, `'b'` or a name; nothing = robot A). `agentOnlyA(which, what)` guards the calls that are robot A's (map, autopilot, camera, curling, `run`).
   - On extra robots, `agentOnExtra(r, label, fn)` sets `r.st.auto = { ac }` while Claude drives; `extraSend()` sends through `robotSend`. `stopExtraRobots()`, `stopRobot(r)` and manual input in `driveRobot()` abort it. `extraStatus(r)` is `status('b')`. `sightReport()` adds `robots` for `look()`. Then floating panels, tabs, the main render loop `frame()` (it calls `cgTick` and `sightTick`), and PWA registration.

Top-level `function` declarations are globals. They can be hot-patched in a running page with `(0, eval)(source)`. `const` bindings can't be.

## Robots (B47)

- **The model:** `robots` is a list of `{ id: 'a' | 'b', primary, team, sphero, st }`.
  - **Robot A** (`primary`) *is* the global `sphero` + `state`, so every older feature keeps working unchanged.
  - **Extra robots** (`makeExtraRobot`) have their own `Sphero` instance and a small state (`newRobotState()`: `lastSample`, `lastSent`, `lastReq`, `lastHeading`, `headingOffset`, `voltage`, boost timing).
  - Their sensors are described under "Details panels" below.
- **Details panels:** `viewR()` is the robot shown in the Power, Device, Sensor stream, 3D, Collision and Link health panels (`viewRobotId`, set with **Show details** / `selectViewRobot`, which clears the charts and ends aiming on the robot it leaves).
- **Input layer (B48):** every input is a source: `keys`, `touch` (on-screen pad), `tilt`, and `gp0`, `gp1`… (one per controller).
  - `bindOf(src)` is `'auto'` (follows `driveTarget()`), a robot id, or `'off'`; `srcRobot(src)` resolves it (null if that robot isn't connected). `setBind(src, b)` saves to `inputs.bind`; `autoPair()` pairs two controllers with two robots once per visit without saving.
  - `ctl.pads` holds one `pc` per controller (`newPad`): its own `mode`, `turbo`, `racing`, `tank`, aim, spin, `vec`, `cmd`, `hold` and `robot`. Shared: rumble on/off, macros (robot A's), trick score, the camera director, the toast. `firstPad()` drives the Drive card's controller row.
  - Only `mapping === 'standard'` gamepads become controllers; others (the 3Dconnexion SpaceMouse receiver shows up as a 6-axis, 2-button gamepad) go in `ctl.ignored` and are listed in the card.
  - `pollGamepad()` reads every pad each frame and calls `pollPad(pc, gp)`. `driveTick()` calls `driveRobot(r)` for every robot; a robot with no input bound to it is left alone.
  - After `stopDrive()`, `pc.hold` keeps a controller from restarting its robot until its sticks and triggers are let go.
  - The Controllers card: `renderControllers()`, `drawControllers()` (live sticks, triggers, A B X Y, turbo). `inputsFor(r)` feeds the Robots card's "driven by".
- **Held ball (B41):** `held` (declared early, next to `sendDrive`) and `isHeld(r)`. `heldStart(r)` turns stabilisation off, the tail light on and streams `heldGroups()` (attitude + accelerometer) every 50 ms via `streamHeld()`; `streamExtra()`/`startStreaming()` keep that stream while it's held. `heldSample()` (called from both sensor handlers) turns tilt into `held.vec` (`held.cfg`; x = roll − r0, y = pitch − p0, checked on a real Mini held tail light toward you: the Tilt game's pitch sign is the opposite), smoothed by an EMA (`held.cfg.smooth`, default 0.6, `held.raw`) before the dead zone (`held.cfg.dead`, a fraction of full tilt, default 0.22), and disarms on free fall (< 0.35 g for 80 ms) or a jolt (> 4 g); a 100 ms timer disarms on a stale stream. `srcRobot('held')` is "the other ball" for `auto`, and no source ever resolves to the held ball; `sendDrive`, `robotSend`, `padTank`, `extraSend` and scripts' `needBot` refuse to drive it. `heldStop()` restores everything. Each set-up step has its own try: the real SM-9434 answers `16:0c` (stabilisation) with ERR 2, so `heldStart` falls back to `rawMotors(0, 0)` (`held.rawOff`) and `heldStop` sends `drive(0)` to bring the control system back. The mock refuses it too with `__bots[i].noStab = true`.
- **Header:** `renderHeader()` lists every connected robot; Sleep and Disconnect loop over `liveRobots()`.
- **Bumper cars (B14):** `bumper` state; `bumperCollision(r, d)` is called from both robots' collision handlers and pairs them within `BC.PAIR_MS`; `bumperHit()` judges by `bcSpeed()` (max measured speed in the 600 ms before, from `bumper.hist`; falls back to the commanded speed). `bumperLed(r, now)` is the game's colour: robot A's goes through `ledDesired()`, extra robots get it from the game's 100 ms loop. `bumperEnd()` flashes the winner, then `bumperRestoreLeds()`.
- **Keys:** Space = `stopDrive()` (every robot); Tab = `swapDriveRobot()` (only with two robots connected, otherwise normal focus). `endAiming(r)` clears `st.aiming`; `driveTick` calls it when you steer an aiming robot.
  - `showSample()` feeds the value table, charts, recording and 3D view. `showPower()` feeds the Power panel.
  - `readInfo()`, `renderStats()` and `drawOrientation()` read `viewR()`. Robot A's map, fusion and autopilot side effects stay in `onSensorPacket()`.
  - Extra robots stream `extraLayout()`: A's selected sensors plus attitude, position and velocity, re-sent by `restreamExtras()` whenever A's streaming changes. They're decoded by `extraSensorPacket()` using `r.st.activeFields`.
- **Aim & lights and Motor test** also act on `viewR()`. `syncAimLightsPanel()` shows the picked robot's values in that panel.
  - Robot A's light, tail light and stabilisation now live in `state.led` (`{ colour, mode }`), `state.backLed` and `state.stab`, not in the panel's inputs. `ledDesired()` reads `state.led`; `applyBackLED()` sends `state.backLed`.
  - Extra robots keep `st.backLed`, `st.stab` and `st.aiming`.
- **Colours:** a robot's colour is its light: `robotColour(r)` (A: `state.led.colour`; others: `robotMeta(r).colour`).
  - `setRobotColour(r, hex)` refuses a colour `coloursAlike()` to another connected robot's (hue within 30°, or two whites/greys; "off" is always allowed). `setManualColor()` (robot A) goes through it too.
  - `claimRobotColour(r)` on connect picks a spare colour if its remembered one is taken.
- **Manual controls:** `driveTarget()` is the robot the manual controls drive (`driveRobotId`, chosen with **Drive this** / `selectDriveRobot`; it falls back to A). `driveTick()` and the controller module (`drvSt()`) use it. `robotSend(r, speed, heading)` sends to any robot, with the start-up boost.
- **Robot A only, for now:** automatic modes (`state.mode`: autopilot, replay, scripts, games, Claude's calls), fences, keep-in-view, the camera, the map and macros all act on robot A.
- **Safety:** `stopDrive()` stops every robot (`stopExtraRobots`).
- **Names and colours** are stored per device id in `robots.meta`. `renderRobots()` draws the Robots card (`#robotList`) and the "driving" badge (`#driveRobot`).
- **Connecting:** `Sphero.request(taken)` refuses a device already connected in the page. `MAX_ROBOTS = 2` for now.
- **Next steps:** B51 (two-colour camera tracking), then camera driving for robot B. B48 (input layer) and B13 (robot parameter) are done.

## Coordinate frames (the source of most bugs)

- **Raw:** the robot's locator in cm (sensor value × 100). It's also the frame the camera homography was fitted in, so camera positions (`camFloor()`, `cgBall()`) are raw too. Raw axes don't rotate when the heading is reset.
- **User/map:** raw minus `map.origin`, rotated by `state.headingOffset` (`locToUser`/`rawToUser`, inverse `userToRaw`). Heading 0 drives toward +y, heading 90 toward +x, and headings are clockwise degrees (`rotCW`). Auto-aim and the heading self-check rotate this frame, so **map coordinates change when the offset changes**.
- **Video pixels:** `cam.H` maps raw to pixels (`applyH`), and `pixelToRaw` goes back. To remember a spot seen in the picture, keep its **video pixel**, not its map coordinates.
- **After a page reload, `headingOffset` is unknown** (it isn't persisted). Run `autoAim()` before precise driving; curling does this at Start. A throw also corrects the offset by 0.6 × its error when it's off by more than 10°.
- **Robot heading** = user heading + offset. `autoDrive(speed, userHeading)` handles that.

## Testing (the simulator)

```bash
pip install playwright && python3 -m playwright install chromium
python3 tests/smoke_test.py            # 13 checks, about 2 minutes; --headed to watch, --screenshots to refresh docs/images
python3 tests/gamepad_test.py          # 19 checks for the Xbox controller (B01-B09), about 1 minute
python3 tests/gamepad_camera_test.py   # 10 checks for controller + camera (B10-B11), about 2 minutes
python3 tests/multi_robot_test.py      # 20 checks for two robots in one page (B47), about 1 minute
python3 tests/controllers_test.py      # 11 checks for the input layer and two controllers (B48), about 1 minute
python3 tests/agent_robots_test.py     # 8 checks for Claude's robot parameter (B13), about 1 minute
python3 tests/bumper_test.py           # 10 checks for bumper cars (B14), about 1 minute
python3 tests/held_ball_test.py        # 11 checks for the held ball, header, Sleep and Disconnect (B41), about 1 minute
```

How the simulator works:
- **`mock_bluetooth.js`:** a fake Mini that decodes real packets and runs simple physics.
  - Start the ball at `__bot.x = -45; __bot.y = -15` (world cm). There's a box obstacle at x 20–60 / y 40–80.
  - Walls default to x −90…130 / y −70…150; widen them with `window.__walls = [xMin, xMax, yMin, yMax]` before the mock loads.
  - `__bot.hOff` scrambles the robot's heading, for testing auto-aim.
- **Bumping:** the two fake robots are 4.5 cm balls: a robot can't drive through the other; bumping gives both a collision packet (speed byte set) and knocks the other back 3 cm. `__collide(i, speed)` sends a lone collision (like a wall). Only connected robots bump.
- **Two robots:** `mock_bluetooth.js` has two fake robots. The first `requestDevice()` gives A (`__bot`, which is also `__bots[0]`), the next gives B (`__bots[1]`). Set `window.__pick = 0` to make the chooser return robot A again.
- **`mock_gamepad.js`:** a fake Xbox controller. Call `__pad.connect()`, `__pad.set('A', 1)`, `await __pad.tap('RB')`, `__pad.stick('L', x, y)`; rumbles are recorded in `__pad.pad.effects`. The fake robot also understands raw motors (tank-style physics). Keep the ball away from the box obstacle when a test needs it to move.
- **`mock_camera.js`:** a canvas webcam that draws the ball in perspective, plus decoys. `window.__toy = { x, y }` adds a green card, and `__camProj(x, y)` gives its pixel.

Testing tips:
- Run Python with `-u` so output isn't buffered.
- In `page.evaluate`, wrap long calls as `(async () => JSON.stringify(await …))()`.
- After camera calibration, call `autoAim()` before checking `goTo` accuracy; otherwise the first drive can miss while the heading self-check settles.
- Test camera features at a 1:1 device pixel ratio, but remember real Macs are 2×. Canvas maths uses CSS pixels (`sizeCanvas`).

## Releasing

1. Run `scripts/bump-version.sh 1.9`, which updates VERSION, BUILD and the sw.js cache name.
2. Add an entry to `CHANGELOG.md`.
3. Run the smoke test.
4. Commit and push. Pages updates by itself.
5. Run `scripts/build.sh`, then create a GitHub release (tag `v<version>`) and attach `dist/Sphero-Console-mac-<v>.zip`, `dist/sphero-console-web-<v>.zip` and `dist/sphero-mini-kit.skill`. Don't attach the unzipped `.app` folder: it loses its executable bit.
6. If the skill's instructions changed, update `skill/SKILL.md`. Keep its name `sphero-mini-kit`.

The Mac app is a shell launcher (`mac/SpheroConsole`). It serves `Contents/Resources/web` on 127.0.0.1:8137 for 2 minutes with `/usr/bin/python3 -m http.server`, then opens Chrome with `--app=`. Its executable bit must survive: keep `zip -y`, and `chmod 755` happens in build.sh.

## Driving the real robot through Claude in Chrome

1. **Use a normal tab.** Claude can only act in ordinary tabs in its own tab group: the Pages URL or http://localhost:8137/. It can't act in the Mac app's window, installed-app windows or `file://` pages. Each address keeps its own localStorage (boost, calibrations, curling target).
2. **The person connects the robot.** They click Connect and pick it; Chrome requires a person for that. Then they tick **Allow Claude to control** and turn the camera on. The robot accepts **one** Bluetooth connection, so it must be disconnected elsewhere first.
3. **Check:** `spheroAgent.status()`, `camera()`, `getBoost()`. On carpet, check the boost kick is right for that floor, because it's stored per address.
4. **Precise driving:** `autoAim()` first. Then `look()` + screenshot, then `goTo`, `goToObject`, `route`, `curling` + `curlThrow`.
5. **Screenshot pixels to video pixels:** multiply by `innerWidth / screenshotWidth`, subtract the `#sightView` rect and `sight.view.ox/oy`, divide by `sight.view.sc`, then use `pixelToMap`.
6. **Tool output quirks:** the extension sometimes blocks tool output as "cookie/query string data". Return a few values joined into plain text instead of `JSON.stringify` of big objects. Don't leave an endless promise as the last expression.

## Things learned on real hardware

- **Carpet** needs a kick (about speed 110–120 for 350 ms) to break away, but the ball keeps rolling down to about 60. That's what the start-up boost and "Calibrate for this surface" are for. Coasting fooled the first calibration, so it measures after the momentum fades.
- **Mini quirks:** it answers stabilisation (16:0C), SKU (11:38) and uptime (11:39) with ERR 2 "bad command id". That's harmless and logged at connect.
- **Collision config:** sources disagree on the order of the thresholds, so all four are set to the same value. The default threshold is 50.
- **Webcam colour:** a Logitech C920e on macOS exposes no focus or exposure controls to the browser (`getCapabilities()` returns `{}`). Its auto exposure renders the magenta LED as blue-white (tracking hue ≈ 190–212°), which works fine.
- **Camera calibration:** with the webcam mounted low it reached 1.5–2 cm typical error. Measured drift after a square without the camera: about 7.5 cm.
- **Colour finding (sight):** it misses pale markers (light orange post-its), and warm wooden furniture reads as "orange". Strong pink, red, yellow and green work best; avoid blue (the ball looks blue).
- **Reflections:** a bright reflection once hijacked tracking and caused a run-away, which the jump gate in `camProcess` now prevents.
- **Thick paper markers** make the ball wobble on their edges, so thin post-its are better.
- **Real accuracy by sight:** 2–3 cm to a target; a figure-of-eight around two markers was within about 3 cm of the line for half the run.
- **Curling on thick carpet:** power 205 went about 96 cm with the 1.3 s push. A 0.6 s push was far too short.

## Ideas and backlog

- **Backlog:** `docs/2027_NP_Backlog.md` is the working backlog (B01–B73, easiest first, with dependencies and status). Update the Status column as items are done. B47 (multi-robot core), B48 (input layer) and B51 (two-colour tracking) are the foundations.

- **Two robots:** the owner now has a second Mini. Ideas are collected in `docs/IDEAS-TWO-ROBOTS.md`: the held-ball controller, two-player games, you vs Claude, co-operative modes, and the multi-robot groundwork plus a suggested order.
- **Xbox controllers:** ideas in `docs/IDEAS-XBOX-CONTROLLER.md`: a control scheme with driving modes, rumble, two controllers for two balls (claim-a-ball), party and instructor modes, sofa mode, and an input layer that binds sources to robots. Today `pollGamepad()` reads only the first pad (left stick drives, B = STOP).

- **3Dconnexion SpaceMouse:** drive with WebHID. Push or tilt the cap to roll, twist to steer or aim, buttons for STOP and the boost.
  - **Catch:** with 3Dconnexion's driver (3DxWare) running, WebHID receives no input reports, so the user must quit the driver while driving.
  - Report formats differ by model. Older devices send translation (report 1, 6 bytes) and rotation (report 2, 6 bytes) separately.
  - Wireless and newer devices (SpaceMouse Wireless `0x256F:0xC62E` cabled / `0xC62F` receiver, Pro Wireless `0xC631/0xC632`, Compact `0xC635`; Universal Receiver `0xC652`) send **report 1 with 12 bytes**: tx, ty, tz, rx, ry, rz as little-endian int16, roughly ±350.
  - Buttons come in report 3 as a bitmask; the SpaceMouse Wireless has 2 buttons.
  - Use `navigator.hid.requestDevice({ filters: [{ vendorId: 0x256F }, { vendorId: 0x046D, usagePage: 1, usage: 8 }] })` (usage page 1, usage 8 = multi-axis controller).
  - Feed the axes through `sendDrive()` like the gamepad, with a dead zone and a sensitivity setting.
  - Test with a fake `navigator.hid` device in the simulator.
- **Measurements:** true speed calibration (speed units → cm/s with the camera), a slip map, response time, recording video with telemetry.
- **Games:** Simon says with coloured pads, race-the-Claude (touch every marker), slalom gates, hot-and-cold.
- **Sight:** better detection of pale markers (adaptive saturation), auto-detect the curling target from the picture.
- The owner's personal skill (`sphero-mini-console`) predates the camera features.
