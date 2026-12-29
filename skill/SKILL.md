---
name: sphero-mini-kit
description: Set up, drive, test and extend a Sphero Mini robot ball with the bundled Sphero Console app (Web Bluetooth, Chrome), including the optional webcam features, camera games and curling, and letting Claude control it or drive it by sight through Claude in Chrome. Use when someone mentions a Sphero Mini or the Sphero Console.
---

# Sphero Mini Kit

This skill comes with **Sphero Console** (version 1.8), a ready-made app for the Sphero Mini robot ball. It talks to the robot directly over Bluetooth using Chrome's Web Bluetooth, with no install from Sphero and no account. It offers:

- **Driving:** an on-screen pad, keys, an Xbox controller (Arcade, Racing and Tank modes, turbo, precision, D-pad macros, drift tricks, rumble; Menu shows the button map), or phone tilt; aiming; LED colours and reactions.
- **Diagnostics:** battery, firmware, link health, live sensor charts, a 3D orientation view, CSV recording and a raw packet console.
- **Play:** an autopilot that follows a drawn route or shape using the robot's position sensor, an obstacle map with auto-explore, record and replay, a tilt game that uses the ball as the controller, and a JavaScript script runner.
- **Start-up boost:** a short kick from standstill, with a "Calibrate for this surface" button. On carpet a Mini can need about speed 110 just to start moving.
- **Camera (optional):** any webcam looking down at the floor.
  - It tracks the ball by the colour of its light. After a one-click calibration it knows where the ball really is on the floor.
  - Built on that: **steer by camera** (corrects wheel slip), **click to go** and **draw a route** on the video, **auto-aim** (forward = up the picture), **fences** (keep-in and keep-out areas) and **keep the ball in view** (the picture's edge is a fence, so the ball can't get lost; on by default).
  - Everything still works without a camera.
- **Camera games** (Play → Camera games):
  - **Coin collector:** coins appear on the real floor in the video, and you drive over them against the clock.
  - **Race track:** draw a track on the floor, then race laps with a lap timer, checkpoints, a ghost of your best lap and an autopilot lap.
  - **Follow me:** the ball chases a coloured card or toy.
  - **Curling:** a post-it is the target. Each player drags from the ball to aim and set the power, the ball gets one push, and the camera measures how close it stopped. Play against Claude or another person.
- **Two robots:** "Connect another" adds a second Mini. The Robots card names and colours each one, and picks which one the manual controls drive. STOP stops both. Robot A keeps every other feature; `spheroAgent.robots()` lists them. Claude can drive either robot by adding the robot as the last argument (`roll(0, 80, 1000, 'b')`, `status('Green')`, `stop('b')`): status, getSensors, roll, spin, setColor, setTailLight, setForward and stop work on robot B; the map, autopilot, camera and scripts are robot A's for now.
- **Held ball:** in the Controllers card pick "Hold Green": tilting that ball drives the other one (stabilisation off on the held ball, tail light toward you, Set forward to zero it). Dropping it stops the runner. `spheroAgent.heldBall()` reports it.
- **Bumper cars:** the Bumper cars tab (two robots, no camera): lives on each ball's light, the faster ball wins a bump, walls don't count. `spheroAgent.bumperCars()` reports the game.
- **Controllers:** the Controllers card sets what each input drives (each Xbox controller, keys, on-screen pad, tilt). Two controllers and two robots pair up: controller 1 → robot A, controller 2 → the other. `spheroAgent.controller()` lists them; `spheroAgent.bindInput(source, robot)` changes one (needs Allow).
- **Remote control by Claude** (`window.spheroAgent`), off until the person ticks "Allow Claude to control". With the camera on, this includes **driving by sight**: an annotated full-window camera view Claude can screenshot, with a centimetre grid on the floor.

Bundled files (paths relative to this skill's folder):
- `app/Sphero Console.app/` is the macOS app, unpacked. The web files are inside it at `Contents/Resources/web/`.
- `app/web/` holds the same app as plain web files (index.html, manifest.webmanifest, sw.js, icons) for any other system.
- `README.md` is a short guide for the person.

Requirements: Google Chrome or Microsoft Edge on macOS, Windows, ChromeOS or Android. On Linux, Web Bluetooth must be enabled in chrome://flags. Firefox and Safari don't support Web Bluetooth. On iPhone, the Bluefy browser works. A Sphero Mini, charged. Optionally, any USB webcam that can see the floor.

## 1. Getting it running

**Online:** the app is published at **https://cprasmu.github.io/Sphero-Console/**. Opening it in Chrome or Edge is the quickest start: no download, it works offline after the first visit, and Claude in Chrome can control it there directly (navigate Claude's tab to that address instead of localhost). Source, releases and issues: https://github.com/cprasmu/Sphero-Console.

To use the bundled copies instead, ask which computer the person uses, then:

**Mac (easiest):** zip `app/Sphero Console.app` keeping file permissions (`cd app && zip -r -y -X Sphero-Console-mac.zip "Sphero Console.app"`), make sure `Contents/MacOS/SpheroConsole` is executable first (`chmod +x`), and send them the zip with the file-sending tool. Or, if one of their folders is connected, write the bundle's files there and run `chmod +x` on `Contents/MacOS/SpheroConsole` with device_bash.

They unzip it, drag **Sphero Console.app** to Applications, and the first time **right-click → Open → Open**, because the app isn't from a registered developer. If macOS says it can't be opened or is damaged, the app's executable flag was lost. Fix with `chmod +x "/Applications/Sphero Console.app/Contents/MacOS/SpheroConsole"` (device_bash if the folder is connected, or have them run it in Terminal), or run `xattr -dr com.apple.quarantine "/Applications/Sphero Console.app"`.

What the app does:
- It serves its bundled web files on **http://localhost:8137** (this computer only, 127.0.0.1) **for 2 minutes**, and opens them in a Chrome app window.
- A service worker saves an offline copy, so after the first launch the console loads at http://localhost:8137 even with no server.
- Chrome must be installed in /Applications or ~/Applications.
- It uses /usr/bin/python3 for the 2-minute server; a Mac without python3 offers to install it.
- In the console, **⬇ Install app** (top bar) also installs it as a Chrome app with its own Dock icon.

When you give someone a newer version, put it **next to** the old one with a new name (for example `Sphero Console 2.app`) rather than overwriting their files.

**Windows, Linux, ChromeOS or anything else:** give them the `app/web/` files in one folder. Then either:
- **Just use it:** double-click `index.html` to open it in Chrome or Edge. Bluetooth works from a file, but Claude can't control a `file://` page and offline install won't work.
- **Make it controllable and installable:** serve the folder on localhost, for example `python -m http.server 8137 --bind 127.0.0.1` run inside that folder, and open http://localhost:8137/. Use port 8137 every time so the saved settings, camera calibration and offline copy stay with the same address.

**Connecting the robot:** wake the Mini (tap or shake it), click **Connect** and pick the robot (its name starts with `SM-`). Chrome requires a person to make that choice. A robot accepts **one connection at a time**, so disconnect it in any other window first.

**First thing on a new floor:** press **Calibrate for this surface** in the Drive panel, or call `spheroAgent.calibrate()`. It takes about 20 s, leaves the ball roughly where it started, and stores the right kick and minimum speed in that browser. Without it, slow commands can leave the ball rocking on the spot (carpet) or make it over-eager (hard floors). Check `getBoost()` after a reload or in a new browser profile, because the setting is per browser.

## 2. The camera (optional)

1. Point a webcam down at the floor, as high as the cable allows; a steeper view is more accurate.
2. In the **Camera** panel, press **Turn on camera**. The ball is lit in the tracking colour (magenta by default). Many webcams render that light as blue-white; "Pick colour from video" (click the ball) fixes the tracking colour if needed.
3. Press **Calibrate camera** (or call `spheroAgent.calibrateCamera(40)`). The ball drives to 9 spots in a 30–60 cm square, and the app fits the floor plane, dropping outlier spots. A good result is a typical error of 1–2 cm. The calibration is saved, so recalibrate only if the camera moves.
4. **Auto-aim** makes "forward" point up the picture.

Mac webcams such as the Logitech C920 don't expose focus or exposure controls to the browser, so the camera's own auto settings apply.

## 3. Letting Claude drive it (Claude in Chrome)

1. **Load the tools.** Load the Claude in Chrome tools in one ToolSearch call (tabs_context_mcp, navigate, javascript_tool, computer, tabs_create_mcp, list_connected_browsers). If they aren't connected, say so once rather than retrying.
   - An empty `list_connected_browsers` means the extension isn't installed, signed in or switched on.
   - Fixes: install it from the Chrome Web Store ("Claude"), sign in from its toolbar icon with the same Claude account as the chat, and restart Chrome. In the Claude desktop app, turn it on in Settings → Customize → Connectors → Claude in Chrome.
   - A paid Claude plan is needed.
2. **Open Claude's own tab.** Claude can only act in ordinary tabs inside its own tab group. It **cannot** reach the Mac app's window, an installed-app window, or any `file://` page.
   - Run `tabs_context_mcp` with `createIfEmpty: true`. This opens a **new Chrome window**; tell the person this is expected and their app is untouched.
   - Then `navigate` that tab to the online app (https://cprasmu.github.io/Sphero-Console/) or to `http://localhost:8137/`. Localhost only works if the console has been served there at least once: on a Mac, open the app once. Each address keeps its own saved settings and calibrations.
   - To pick up a **new version**: the person opens the new .app (which serves it for 2 minutes) and closes the app window it pops up; then Claude reloads its tab.
3. **Check it:** javascript_tool `JSON.stringify(await spheroAgent.status())`.
4. **Hand over the robot.** Ask the person to disconnect the robot in their own window. Then, in Claude's tab, they click **Connect**, pick the robot, and tick **Allow Claude to control**. They also turn the camera on if they want it.
   - The tick, the Bluetooth connection and the camera all reset whenever the page reloads.
   - The page also forgets which way the robot faces after a reload. Run `autoAim()` (needs the camera) before precise driving; curling does this by itself at Start.
5. **Drive through `window.spheroAgent`.** All calls return promises.
   - **Reading:** `status()`, `getSensors()`, `getMap()`, `getLog(n)`, `getBoost()`, `help()`.
   - **Scripts:** `run(code)` runs a script with the same commands as the Script tab and resolves to `{ ok, error, output }`. Script commands:
     - `roll(heading, speed, ms?)`, `stop()`, `spin(deg, ms?)`, `delay(ms)`/`wait(s)`
     - `setColor(c)`, `setTailLight(0-255)`
     - `driveTo(x, y, speed?)` (cm from where the script started, y = forward)
     - `driveShape(name, sizeCm, speed?)` (square, triangle, circle, figure8, star, zigzag)
     - `resetHeading()`, `setStabilization(on)`, `getSensors()`, `getHeading()`, `getBattery()`, `onCollision(fn)`, `log(...)`, `random(a, b)`
   - **Shortcuts:** `roll`, `spin`, `setColor`, `setTailLight`, `driveTo`, `driveShape`, `explore(seconds)`, `calibrate()`, `stop()`.
   - **Camera:** `camera()` (status, drift), `calibrateCamera(sizeCm)`, `autoAim()`, `driveToPixel(x, y)`, `fences()`, `cameraGames()`.
   - The person's **STOP** button, **Space**, or touching the pad always overrides Claude.
6. **Be gentle.** Describe each move before making it, keep early tests within about 40 cm, and stop if anything surprises you.
   - Don't leave an endless script's promise as the last expression of a javascript_tool call, because the tool waits for it. End with `; 1` and poll instead.
   - If the tool's output is blocked (it can mistake JSON for cookie or URL data), return a few fields joined into plain text instead of a whole object.

Useful first checks:
- **Battery:** `getBattery()`. It's a single-cell LiPo, about 3.5 V empty and 4.2 V full.
- **IMU health:** sample `getSensors()` for 3 s while still. The gyro should read near 0°/s, the accel magnitude near 1.0 g, and yaw should barely drift.
- **Position:** a short forward and back roll, measured with `posX`/`posY`.

### Driving by sight (camera on and calibrated)

- `look(seconds = 60, floorZoom = false, gridNumbers = true)` opens **What Claude sees**, a full-window camera view over the page. Then **take a screenshot** with the extension's `computer` tool. The view shows:
  - a centimetre grid on the floor, labelled in map cm, where heading 0 drives toward +y and heading 90 toward +x
  - the ball and its heading arrows
  - every coloured object, numbered, with its floor position
  - fences, and the keep-in-view line

  It returns the same facts as data: the ball, `objects` (colour, x, y, distance, bearing from the ball, width), the calibrated area and fences. Close it with `lookClose()`; the person can press Esc. `objects()` refreshes the object list without opening the view.
- **Driving:**
  - `goTo(x, y, speed)` drives to a map point. It returns `arrived` and `missCm`, and makes short correcting hops at the end.
  - `goToObject(id, stopShortCm, speed)` stops short of an object's middle.
  - `route([[x, y], ...], speed)` follows a path, such as a figure-of-eight or an orbit.
- **Turning a spot in a screenshot into floor coordinates:** screenshot pixels are not CSS pixels. Multiply by `innerWidth / screenshotWidth`, subtract the canvas rect (`#sightView` getBoundingClientRect) and `sight.view` (`{sc, ox, oy}`), and divide by `sc` to get video pixels. Then `pixelToMap(px, py)`. Keep the **video-pixel** position of a target: map coordinates change whenever auto-aim or the heading check turns the map, but `pixelToMap` on the same video pixel stays right.
- **Colour detection** finds saturated colours. Pale things (light orange post-its) are missed, and warm wooden furniture shows up as "orange". Strong pink, red, yellow or green markers work best. Avoid the ball's own tracking colour; webcams often see a magenta-lit ball as blue-white, so blue markers can confuse the tracking.
- **Typical real accuracy:** 2–3 cm to a target, with route ends within about 2–4 cm.

### Playing curling against the person

- **Setup:** Camera games → Curling. The person (or Claude, by setting `cg.curl.target` from a clicked point) sets the target post-it. Start uses the ball's spot as the start line and runs a quick direction check.
- **The person's turn:** they can drag from the ball on screen, or use an Xbox controller (right stick aims, hold A to charge, let go to throw).
- **Taking a turn:** `curling()` returns the phase, whose turn it is, the score, the target, the start, `bearingToTarget`, `distanceToTargetCm`, the stones and the full throw `history` (heading, power, travelledCm, wentDeg). On Claude's turn, call `curlThrow(headingDeg, power 50–230)`: one push of 1.3 s at that speed, then the ball stops on its own.
- **Judging power:** use the history to learn power against distance on that floor. On thick carpet, power 205 travelled about 96 cm. The person's drag sets power as 50 + 1.6 × drag length in cm, so dragging from the ball up to the target gives about the right strength.

## 4. Changing the app

The source is a single file: `app/web/index.html`, the same file found inside the Mac app at `Contents/Resources/web/`.

- **Edit and test:** edit a copy, and test it in headless Chrome against a mock `navigator.bluetooth` device before handing it over. For camera features, add a fake webcam: render the simulated ball through a perspective homography onto a canvas and return `canvas.captureStream()` from `getUserMedia`.
- **Deliver** the new version **next to** the old one.
- **Rebuilding the Mac app:** the bundle is `Contents/Info.plist` (bump the version), an executable `Contents/MacOS/SpheroConsole` script, `Contents/Resources/AppIcon.icns` and `Contents/Resources/web/`. Keep the executable flag set.
- **Offline copy:** the service worker is network-first. Bump its cache name in sw.js (`sphero-console-vN`); serving the new files once then refreshes the offline copy.
- **Quick fixes in Claude's tab:** top-level `function` declarations can be replaced in the running page with `(0, eval)(source)`. Still ship the fix in a new version afterwards.

Key internals of index.html:
- **Driving:**
  - `sendDrive()` is the only path for rolls with speed > 0. It applies the boost and the fence and keep-in-view guard (`fenceBlocks`).
  - `autoDrive()` sends rolls for automatic modes.
  - `takeControl`/`stopAuto` handle mode ownership and manual override.
  - `runPath()` is the pure-pursuit autopilot, with stuck detection, an overshoot stop and a runaway guard.
  - `preciseArrive()` makes the correcting hops at the end of a drive.
- **Heading and positions:**
  - `state.headingOffset` and `setHeadingOffset()` define the "user" frame, in which forward is always up. A self-check corrects the offset from real motion.
  - `posRaw()` is the locator position plus the camera correction.
  - `rawToUser`/`userToRaw` and `pixelToRaw`/`pixelToMap` convert between the frames.
- **Camera:**
  - `camProcess()` finds the ball, preferring the blob near its last position so reflections can't make it jump.
  - `fitHomography()` fits the floor plane; `autoAim()` lines up forward with the picture.
- **Games and sight:** `cg` (camera games, including `cg.curl` and `curlThrow`), `sight` and `sightTick` (What Claude sees), and `window.spheroAgent` (the remote API, gated by the Allow checkbox).

## 5. Protocol notes (Sphero API v2 over Bluetooth LE)

**Discovery:**
- The robot's name starts with `SM-`.
- Service `00010001-574f-4f20-5370-6865726f2121`; API characteristic `00010002-…` (write and notify).
- Before anything else, write `usetheforce...band` to the anti-DoS characteristic `00020005-…` (service `00020001-…`).

**Packet format:** `8D flags [tid] [sid] did cid seq [err] data chk D8`.
- Flags: 0x01 response, 0x02 request response, 0x08 reset inactivity timer, 0x10 has target ID, 0x20 has source ID.
- The bytes 8D, AB and D8 inside a packet are escaped as `AB` followed by (b & 0x77).
- The checksum is ~(sum of flags through data) & 0xFF.

**Device IDs and commands:**

| DID | Area | Commands |
|---|---|---|
| 0x10 | API | 00 echo |
| 0x11 | system info | 00 app version, 01 bootloader, 06 MAC |
| 0x13 | power | 03 voltage (uint16/100 V), 04 state, 0d wake, 01 sleep |
| 0x16 | drive | 07 roll `[speed, headingHi, headingLo, flags]`, 06 reset heading, 0c stabilisation, 01 raw motors |
| 0x18 | sensors | 00 streaming mask `[intervalHi, intervalLo, count, mask×4]`, 0c extended mask, 11 collision config, 12 collision event |
| 0x1A | IO | 0e LEDs with a 16-bit mask: 0x000E = RGB, 0x0001 = tail light |

**Sensor data:**
- Data arrives as async 0x18/0x02: big-endian float32 values in mask-bit order, high bit first, then the extended values.
- Locator values ×100 = cm.
- Ignore the odd wrong-sized sample, rather than switching parsing modes on one.

**Collision config:** `[1, t, t, t, t, deadTime]`, with all four thresholds equal, because sources disagree on their order.
