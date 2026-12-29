# Letting Claude (or any script) drive the robot

The page has a small control API, `window.spheroAgent`. Claude reaches it through the
[Claude in Chrome](https://claude.com/chrome) extension, by running JavaScript in the page's tab. Any other
automation that can run JavaScript in the page can use it too.

## Rules built into the page

- **Allow first.** Nothing that moves the robot works until the person ticks **Allow Claude to control** in the top bar. The tick resets when the page reloads.
- **You can always take over.** **STOP**, the Space bar, or touching the drive pad stops whatever Claude or a script is doing.
- **Fences apply.** Fences and the camera's keep-in-view edge apply to Claude's driving exactly as they do to yours.
- **One connection.** The robot accepts one Bluetooth connection at a time. Connect it in the tab Claude is using.
- **Connecting is yours.** Chrome only lets a person choose the robot in the Bluetooth picker. Claude can't connect it.

## Setting up Claude in Chrome

1. Install the Claude extension from the Chrome Web Store and sign in with your Claude account.
2. Open the console in a normal Chrome **tab**: the online version, or `http://localhost:8137/`. The extension can't act on `file://` pages or installed-app windows.
3. Connect the robot in that tab, tick **Allow Claude to control**, and turn on the camera if you want it.
4. Ask Claude to take control. The [`skill/`](../skill) folder is a ready-made Claude skill with all of this in it. You can also download it as `sphero-mini-kit.skill` from Releases.

## The API

Every call returns a Promise. `spheroAgent.help()` lists everything in the page itself.

**Two robots:** every call takes an optional robot as its **last argument**: `'a'`, `'b'` or the robot's name (`'Green'`). Leave it out for robot A. For example `roll(0, 80, 1000, 'b')`, `status('Green')`, `stop('b')`.
- On robot B, Claude can use `status`, `getSensors`, `roll`, `spin`, `setColor`, `setTailLight`, `setForward` and `stop`. `roll`'s `ms` defaults to 1000 there.
- The map, the autopilot (`driveTo`, `driveShape`, `explore`), the camera (`goTo`, `goToObject`, `route`, `driveToPixel`), curling and scripts (`run`) are robot A's for now; naming robot B gives an error that says so.
- Claude can drive A and B at the same time (e.g. two `roll` calls together). STOP, Space, any controller's B, or driving robot B by hand interrupts Claude on it.
- `look()` lists both robots under `robots`. The camera only tracks robot A until two-colour tracking (B51), so robot B comes with its own position estimate instead.

| Call | What it does |
|---|---|
| `status(robot)` | Connection, battery, heading, position, mode, and whether control is allowed. For robot B: its own position estimate, colour, tail light, stabilisation, and what drives it |
| `getSensors(robot)` | Latest sensor sample: pitch, roll, yaw, acceleration, gyro, `posX`/`posY` (cm), velocity |
| `getMap()` | Obstacle map: bumps and the driven path in cm, plus the robot's position |
| `getLog(n)` | The last *n* lines of the packet log |
| `run(code)` | Runs a script, with the same commands as the Script tab → `{ ok, error, output }` |
| `roll(heading, speed, ms, robot)` · `spin(deg, ms, robot)` · `setColor(c, robot)` · `setTailLight(0–255, robot)` · `setForward(robot)` | Simple moves and lights, on either robot. `setForward` makes the way the robot faces heading 0. Colours stay exclusive: a colour too close to the other robot's is refused |
| `driveTo(x, y, speed)` · `driveShape(name, sizeCm, speed)` | Autopilot moves (shapes: square, triangle, circle, figure8, star, zigzag) |
| `explore(seconds)` | Bounce around and map what it hits |
| `calibrate()` · `getBoost()` | Measure the start-up boost for this floor, and read it |
| `camera()` | Webcam status, the camera's view of the position, and drift |
| `calibrateCamera(sizeCm)` · `autoAim()` | Calibrate the camera (the ball drives a square), and make forward = up the picture |
| `driveToPixel(x, y)` | Drive to a point in the video |
| `fences()` · `cameraGames()` | Current fences, and the state of the camera games |
| `look(seconds, floorZoom, gridNumbers)` | Opens **What Claude sees** and returns the ball, the coloured objects (with floor positions) and the fences. Take a screenshot to see it. |
| `lookClose()` · `objects()` | Close that view · refresh the object list without opening it |
| `goTo(x, y, speed)` | Drive to a floor point, in map cm → `{ arrived, missCm }` |
| `goToObject(id, stopShortCm, speed)` | Drive up to an object seen by the camera |
| `route([[x, y], …], speed)` | Follow a path through floor points |
| `heldBall()` | The held-ball controller: which ball is held, what it drives, whether it's armed (a drop disarms it), its tilt in degrees and the steering it gives |
| `bumperCars()` | The bumper cars game: running, countdown, each player's lives and wins, the winner, the last hits |
| `curling()` · `curlThrow(heading, power)` | Curling: the game state, whose turn it is and the throw history; take Claude's throw (power 50–230) |
| `robots()` | Every connected robot: id (`a`, `b`), name, colour, battery, position, which one the manual controls drive, and whether Claude is driving it |
| `controller()` | The Xbox controllers: the first one's mode (arcade, racing, tank), turbo %, macros, trick score, camera director (zoom, pan), curling aim and power; `controllers` (each one, its mode and the robot it drives) and `inputs` (what the keys, on-screen pad and tilt drive) |
| `bindInput(source, robot)` | Choose what an input drives. `source`: `keys`, `touch`, `tilt` or `gp0`, `gp1`…; `robot`: `auto` (follows Drive this), `off`, or a robot id (`a`, `b`). Needs Allow. |
| `stop(robot)` | Stop everything, or only the named robot (always allowed) |

### Coordinates

- **Map:** map coordinates are centimetres on the floor. Heading 0 drives toward +y and heading 90 toward +x.
- **Auto-aim** turns the map so that +y is "up the picture".
- **Map coordinates can change.** They rotate when the heading is re-measured. To remember a spot seen in the video, keep its **video pixel** position and convert it with `pixelToMap(px, py)` when you need it.

### After a page reload

The robot connection, the Allow tick and the camera all reset. The page also no longer knows which way the robot faces, so run `autoAim()` before precise driving. Curling does this by itself when it starts.

### Tips for javascript_tool

- **Long-running calls:** don't leave an endless promise as the last expression; end with `; 1` and poll.
- **Blocked output:** if the extension blocks the output as "cookie/query string data", return a few values joined into plain text instead of a whole JSON object.
