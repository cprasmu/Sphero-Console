# Sphero Console

**Drive, diagnose and play with a Sphero Mini, straight from Chrome.** No Sphero app, no account, nothing to install. It talks to the robot over Bluetooth using Chrome's Web Bluetooth. Add any webcam and the ball knows where it really is on the floor, which opens up camera games, fences and driving by sight. It can also let **Claude** (Anthropic's AI) drive the robot, if you allow it.

**▶ Try it: https://cprasmu.github.io/Sphero-Console/**: open it in Chrome, wake your Mini and press **Connect**.

![The console connected to a Sphero Mini](docs/images/console.png)

## What it does

- **Drive:** an on-screen pad, W A S D keys, an **Xbox controller** (Arcade, Racing and Tank modes, turbo, precision, macros, drift tricks, rumble, camera director, curling throws), or by tilting a phone. Aim the robot, set the LED colours, and make the light react to bumps and low battery.
- **Diagnose:** battery voltage and charge, firmware and device details, link health, live sensor charts (attitude, accelerometer, gyroscope, battery), a 3D orientation view, CSV recording and a raw packet console.
- **Play:**
  - **Autopilot** follows a route you draw, or a shape, using the robot's own position sensor.
  - An **obstacle map** with **auto-explore**.
  - **Record and replay.**
  - A **tilt game**, where you hold the ball and use it as a controller.
  - A **script runner** for small JavaScript programs.
- **Start-up boost:** on carpet a Mini needs a hard kick to get moving. **Calibrate for this surface** measures your floor and sets the kick for you.
- **Camera (optional):** point any webcam down at the floor and calibrate it once, and the app knows where the ball really is.
  - **Steer by camera:** corrects wheel slip.
  - **Click to go** and **draw a route** on the video.
  - **Auto-aim:** forward = up the picture.
  - **Fences:** keep-in and keep-out areas.
  - **Keep the ball in view:** it can't roll out of the picture and get lost.

### Two robots

Connect a second Mini with **Connect another** (top right). The **Robots** card lists both robots, each with:
- a name and a colour you can change. The colour is its light, and each robot must have its own: a colour too close to the other robot's is refused.
- battery and position
- **Drive this**: the pad, keys, Xbox controller and phone tilt then drive that robot
- **Show details**: the Power, Device, Sensor stream, 3D orientation, Collision, Link health, **Aim & lights** and **Motor test** panels show and control that robot (each panel's title says which)
- **Tab** swaps which robot the keys and pad drive (the panels follow if they were showing the robot you drove); **Space** is still STOP for every robot
- Aiming a robot never locks it: steering it, or moving the panels to the other robot, ends the aiming
- **Identify**: flashes its lights
- The **Controllers** card lists each Xbox controller, the keyboard, the on-screen pad and phone tilt. Choose what each one drives: the robot picked with Drive this, a particular robot, or nothing. Two controllers and two robots pair up by themselves (controller 1 → robot A, controller 2 → the other), each with its own mode and turbo. Each controller has a live view of its sticks and a Rumble test button
- **Set forward**
- Disconnect / Reconnect

**STOP**, Space and the controller's B stop **both** robots. The autopilot, map, camera, games and scripts still work on the first robot (A); Claude can roll, spin, light and stop either robot. More two-player games and two-robot camera tracking come next (see [the backlog](docs/2027_NP_Backlog.md)).

**Held ball:** in the Controllers card, pick **Hold Green** (or Blue), hold that ball with its tail light facing you and press **Set forward**. Tilting it then drives the other ball; level means stop. Its motors are off while you hold it, and dropping it stops the other ball.

**Bumper cars** (the Bumper cars tab, no camera needed): ram the other ball. Each ball's light shows its lives, bright when full and blinking on the last one. The faster ball wins a bump and the slower one loses a life; head-on at the same speed, both do. A hit only counts when both balls feel it, so walls don't count. Last ball with lives wins. With one controller, the **Keys → 1st robot, controller → 2nd** button sets up two players.

### Camera games

| | |
|---|---|
| ![Coin collector](docs/images/game-coins.jpg) | ![Race track](docs/images/game-race.jpg) |
| **Coin collector:** coins appear on your real floor. Drive over them against the clock. | **Race track:** draw a track on the floor and race laps, with checkpoints, a lap timer, a ghost of your best lap and an autopilot to race against. |
| ![Follow me](docs/images/game-follow.jpg) | ![Curling](docs/images/game-curling.jpg) |
| **Follow me:** show it a coloured card or toy and the ball chases it, keeping its distance. | **Curling:** a post-it is the target. Drag from the ball to aim (a longer drag throws harder). The ball gets one push, and the camera measures who got closest. Play a friend, or Claude. |

### Claude can drive it

The page has a small control API, `window.spheroAgent`. With the [Claude in Chrome](https://claude.com/chrome) extension, Claude can use it to run diagnostics, drive shapes, explore, calibrate, and play curling against you. With the camera on, Claude can also **drive by sight**: the "What Claude sees" view lays a centimetre grid over the floor and labels everything coloured, so Claude can look and then drive to things.

![What Claude sees](docs/images/claude-view.jpg)

With two robots, Claude can drive both (and both at once) by naming the robot in each call; the camera-based driving stays with robot A for now.

Nothing happens until you tick **Allow Claude to control**. **STOP**, the Space bar, or touching the drive pad always takes control back. See [docs/CLAUDE.md](docs/CLAUDE.md) for the API, and [`skill/`](skill/) for a ready-made Claude skill.

### Xbox controller

1. Pair an Xbox controller with your computer over Bluetooth (hold the pair button on its top edge until the logo flashes quickly).
2. Open the console and press any button on the controller.
3. Press **Menu** for the full button map.

| Control | What it does |
|---|---|
| **Left stick** | Drive. In Arcade, point the way to go; in Racing, steer; in Tank, the left motor. |
| **RT / LT** | Racing: throttle and brake. Keep holding LT when stopped to reverse. |
| **Right stick** | Aim: turn the ball on the spot until the tail light faces you, then let go. Like the Sphero app, that way becomes forward. Clicking it sets forward straight away. (In Tank, the right motor.) |
| **B** | STOP, always |
| **LB** | Precision (hold) |
| **RB** | Turbo |
| **A** | Confirm (Go / Play / Start) |
| **X** | Light colour |
| **D-pad** | ▲▼ max speed; ◀▶ play a macro. Hold View and press ◀ or ▶ to record one. |
| **LT quick tap while turning** | Spin! Tick Tricks to score spins and combos. |
| **View** | Switch mode |
| **Left-stick click** | 🎥 Camera director: the right stick pans the camera view and the D-pad ▲▼ zooms it; click the right stick to reset |
| **Curling, your turn** | Right stick aims (hold LB for fine aim), **hold A** to charge (the rumble builds), let go to throw |

The controller rumbles on bumps, at fences, for coins and laps, and when the battery is low. Chrome only reads a controller in the tab that's in front.

## What you need

- A **Sphero Mini**, charged.
- **Google Chrome** or **Microsoft Edge** on a Mac, Windows PC, Chromebook or Android device.
  - Linux: turn on Web Bluetooth in `chrome://flags`.
  - iPhone/iPad: use the Bluefy browser.
  - Firefox and Safari don't support Web Bluetooth.
- Optional: any USB webcam that can see the floor.

## Getting started

**Online (easiest):** open **https://cprasmu.github.io/Sphero-Console/** in Chrome. Tap or shake your Mini to wake it, press **Connect** and pick your robot (its name starts with `SM-`). After the first visit it also works offline, and **⬇ Install app** in the top bar adds it as an app with its own icon.

**Mac app:** download `Sphero-Console-mac-<version>.zip` from [Releases](../../releases), unzip it, and drag **Sphero Console** to Applications. The first time, **right-click → Open → Open**, because it isn't from the App Store. It serves the bundled console on `http://localhost:8137` (this Mac only) for two minutes and opens it in a Chrome window. Chrome must be installed.

**Run it from this folder (any computer):** run `scripts/serve.sh` (or `python3 -m http.server 8137 --bind 127.0.0.1`) and open http://localhost:8137/. You can also just double-click `index.html`; Bluetooth works from a file, but offline mode and Claude control don't.

**First things to do:**
1. Press **Calibrate for this surface** in the Drive panel. It takes about 20 seconds and teaches the app how hard to push on your floor. Carpet needs a lot more than wood.
2. Optional, with a webcam: in **Camera**, press **Turn on camera**, then **Calibrate camera**. The ball drives a small square so the app can learn the floor. Then press **Auto-aim**. Brightly coloured markers (pink, red, yellow, green) work best for games; avoid blue.

Settings and calibrations are saved in the browser, per web address. So the online version, the Mac app and a local copy each keep their own.

## Project layout

```
index.html              the whole app: HTML, CSS and JavaScript in one file
manifest.webmanifest    PWA manifest (installable app)
sw.js                   service worker: offline copy, network-first
icon-*.png              app icons
VERSION                 version and build number
CHANGELOG.md            what changed in each version
mac/                    Mac app launcher script, Info.plist template and icon
skill/                  the Claude skill (instructions for Claude, plus a short guide)
scripts/build.sh        builds the Mac app, the zips and the .skill file into dist/
scripts/bump-version.sh starts a new version (VERSION + service-worker cache name)
scripts/serve.sh        serves the app on http://localhost:8137
tests/                  end-to-end test with a simulated robot and webcam
ci/tests.yml            GitHub Actions workflow for the test (move to .github/workflows/ to use)
docs/                   API and protocol notes, screenshots
```

## Development

The app has no dependencies and no build step: edit `index.html` and reload. Serve it on localhost (`scripts/serve.sh`) rather than opening the file, so the service worker and Claude control work.

**Testing:** `tests/gamepad_test.py` checks the Xbox controller features with a fake controller. `tests/smoke_test.py` drives the real page in headless Chrome against a simulated Sphero Mini (with simple physics, carpet and walls) and a simulated webcam (a canvas that draws the fake ball on a floor in perspective). The checks cover:
- connecting and reading the battery
- the permission gate for Claude
- the autopilot
- camera calibration
- driving by sight
- keep-in-view
- the coin game
- a full curling end

```bash
pip install playwright
python3 -m playwright install chromium
python3 tests/smoke_test.py                # add --headed to watch, --screenshots to refresh docs/images
python3 tests/gamepad_test.py              # the Xbox controller features
python3 tests/gamepad_camera_test.py       # controller + camera: camera director, curling throws
python3 tests/multi_robot_test.py          # two robots in one page
python3 tests/controllers_test.py          # two controllers, the Controllers card
python3 tests/agent_robots_test.py         # Claude driving either robot
python3 tests/bumper_test.py               # bumper cars
python3 tests/held_ball_test.py            # the held ball steers the other
```

To run the same test on GitHub for every push, move `ci/tests.yml` to `.github/workflows/tests.yml`.

**Making a release:**
```bash
scripts/bump-version.sh 1.9      # sets VERSION, BUILD+1 and the service worker's cache name
# …add a line to CHANGELOG.md, commit, push (GitHub Pages updates by itself)…
scripts/build.sh                 # dist/: Mac app, Mac zip, web zip, sphero-mini-kit.skill
```
Then create a GitHub release, and attach `dist/Sphero-Console-mac-<v>.zip`, `dist/sphero-console-web-<v>.zip` and `dist/sphero-mini-kit.skill`.

**Publishing on GitHub Pages:** go to Settings → Pages → *Deploy from a branch* → `main` / `(root)`. `.nojekyll` makes Pages serve the files as they are.

## How it works

- **Bluetooth:** the app speaks Sphero's API v2 over Bluetooth LE: packet framing, escaping and checksums, the anti-DoS unlock, and commands for driving, LEDs, power, sensor streaming and collision detection. See [docs/PROTOCOL.md](docs/PROTOCOL.md).
- **Position:** it comes from the robot's locator (dead reckoning). With a camera, the ball is found by the colour of its light. A homography, fitted during calibration with outlier rejection, maps the picture to the floor. The camera's position is blended with the locator's to cancel wheel slip, latency-matched.
- **Autopilot:** a pure-pursuit controller with stuck, overshoot and runaway guards. Fences and the keep-in-view edge are checked on every drive command, looking a short way ahead.

## Safety

The robot is small, but it's still a rolling ball. Keep it away from stairs, water and pets' paws. **STOP** and the Space bar always stop everything, including anything Claude or a script is doing.

## Credits

Sphero and Sphero Mini are trademarks of Sphero, Inc. This is an independent hobby project. It isn't affiliated with or endorsed by Sphero. The protocol details come from community reverse-engineering work and testing on a real Mini. Written with Claude (Anthropic).

## Licence

[MIT](LICENSE)
