# 2027 NP Backlog: Sphero Console

The ideas in [IDEAS-TWO-ROBOTS.md](IDEAS-TWO-ROBOTS.md) and [IDEAS-XBOX-CONTROLLER.md](IDEAS-XBOX-CONTROLLER.md), gathered into one backlog, **easiest first**.

## How to read it

- **Effort** (the item's own work):
  - **XS** = under an hour
  - **S** = an evening
  - **S–M** = one or two sessions
  - **M** = a few sessions
  - **M–L** / **L** = a project in itself
- **Order:** sorted by effort. Within the same effort, items you can **start today** (Depends on = "—") come first.
- **Depends on** lists backlog IDs that must be done first. Many small two-robot items only become small once **B47 multi-robot core** is done.
- **Needs:**
  - 🎮 an Xbox controller (🎮🎮 two)
  - ⚪⚪ two Minis
  - 📷 the webcam
  - 🤖 Claude
  - ✋ a held ball as controller
- **Status:** To do · In progress · Done.

## Backlog

| ID | Item | What it is | Effort | Needs | Depends on | Status |
|---|---|---|---|---|---|---|
| B01 | Precision mode | Hold LB to cut max speed to a third | XS | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B02 | Xbox button map | A confirm, X LED colour, RB boost, D-pad shapes and speed, Menu pause, View mode; B stays STOP | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B03 | Rumble feedback | Controller vibrates on bumps, fences and the picture edge, coins, laps, low battery | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B04 | Racing mode | RT throttle, LT brake/reverse, left stick steers | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B05 | Right-stick aim | Turn on the spot with the right stick; clicking it sets forward | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B06 | Tank mode | Each stick drives one motor directly (raw motors) | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B07 | Turbo meter | Boosts drain a meter that refills slowly; shown on screen and by LED brightness | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B08 | Macro pad | Record a move, save it to a D-pad direction, tap to replay | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B09 | Drift tricks | A quick LT tap while turning starts a spin; a "trick mode" scores them | S | 🎮 | — | In review (branch `feature/xbox-controller-B01-B09`) |
| B10 | Camera director | Right stick pans and zooms the camera view; click resets | S | 🎮 📷 | — | In review (branch `feature/xbox-controller-B10-B11`) |
| B11 | Curling: charge and throw | Hold A to charge (rumble builds), let go to throw; aim with the right stick | S | 🎮 📷 | — | In review (branch `feature/xbox-controller-B10-B11`) |
| B12 | Learn my moves | Name a recorded macro so Claude can use it ("do the wiggle") | S | 🤖 | B08 | To do |
| B13 | Claude API: robot parameter | Every `spheroAgent` call takes an optional robot; `look()` reports both balls | S | ⚪⚪ 🤖 | B47 | In review (branch `feature/agent-robots-B13`; camera calls stay robot A's until B51) |
| B14 | Bumper cars | Lives on each ball's LED; a hard hit takes a life; collision data shows who hit whom | S | ⚪⚪ | B47 | In review (branch `feature/bumper-cars-B14`) |
| B15 | Hot potato | A "bomb" timer on one ball's LED passes over on a collision; holder at zero loses | S | ⚪⚪ | B47 | To do |
| B16 | Relay | One ball drives to a post-it "baton", then the other starts from there | S | ⚪⚪ | B47 | To do |
| B17 | Light shows | Two balls as two "pixels": colour sweeps, police lights, music volume | S | ⚪⚪ | B47 | To do |
| B18 | Morse messaging | Tap a message on one ball, the other flashes it out | S | ⚪⚪ | B47 | To do |
| B19 | Robot-to-robot comparison | Compare IMU noise, carpet breakaway speed, battery curves, firmware | S | ⚪⚪ | B47 | To do |
| B20 | Bluetooth limits test | Measure round-trip time and stream rates with two robots in one page | S | ⚪⚪ | B47 | To do |
| B21 | Game-show buzzer | Two people hold a ball each; the first to shake buzzes in | S | ⚪⚪ ✋ | B47 | To do |
| B22 | Claim-a-ball pairing | Press A, a ball flashes its team colour; a dropped controller stops its ball | S | 🎮🎮 ⚪⚪ | B47, B48 | To do |
| B23 | Two pilots, one ball | One player steers, the other controls speed | S | 🎮🎮 | B48 | To do |
| B24 | Swap! | Controllers secretly swap balls every 20–30 s | S | 🎮🎮 ⚪⚪ | B47, B48 | To do |
| B25 | Mirror match | One controller drives both balls, one of them mirrored | S | 🎮 ⚪⚪ | B47, B48 | To do |
| B26 | Held ball: car mode | Tip the held ball for throttle, twist to steer | S | ⚪⚪ ✋ | B41 | To do |
| B27 | Held ball: puppet mode | The runner turns on the spot to face the way you turn the held ball | S | ⚪⚪ ✋ | B41 | To do |
| B28 | Held ball: shake and tap | Shake = boost or "jump", tap = STOP or fire | S | ⚪⚪ ✋ | B41 | To do |
| B29 | Held ball: LED feedback | The held ball shows the runner's state (out of view, bumps, battery, your turn) | S | ⚪⚪ ✋ | B41 | To do |
| B30 | Held ball: buzz feedback | A short motor pulse felt in the hand when the runner bumps (experiment) | S | ⚪⚪ ✋ | B41 | To do |
| B31 | Magic trick | Drive one ball secretly with the held ball under the table | S | ⚪⚪ ✋ | B41 | To do |
| B32 | Coin battle | The coin game with two balls; the golden coin rumbles both controllers | S | ⚪⚪ 📷 | B51 | To do |
| B33 | Pet mode | One ball follows the other like a dog and "gets excited" when it catches up | S | ⚪⚪ 📷 | B51 | To do |
| B34 | Two-ball drift test | Drive both the same route; compare each one's own position with the camera | S | ⚪⚪ 📷 | B51 | To do |
| B35 | Held-ball latency test | Measure "tilt → runner moves" with the camera and timestamps | S | ⚪⚪ ✋ 📷 | B41 | To do |
| B36 | Stick route drawing | Right stick moves a floor cursor, A drops waypoints, RT drives the route | S–M | 🎮 📷 | — | To do |
| B37 | Hot and cold by rumble | Rumble gets stronger nearer a hidden spot: find it by feel | S–M | 🎮 📷 | — | To do |
| B38 | Accessibility / one-button mode | Xbox Adaptive Controller support; one button means "go" while steering is automatic | S–M | 🎮 | — | To do |
| B39 | Coach | After a curling end or a race, Claude reviews the recorded history and suggests better lines and power | S–M | 🤖 | — | To do |
| B40 | Treasure hunt master | Claude hides "treasure" at a spot it saw in the picture and gives clues | S–M | 🤖 📷 | — | To do |
| B41 | **Held ball: tilt to drive** | Hold one Mini (stabilisation off, fast attitude stream) to steer the other; set forward; stop if dropped | S–M | ⚪⚪ ✋ | B47 | In review (branch `feature/held-ball-B41`) |
| B42 | Keep-apart guard | Each ball is a moving keep-out fence for the other, unless a game wants contact | S–M | ⚪⚪ | B47 (B51 for camera) | To do |
| B43 | Follow the leader | Drive one ball; the other follows its path a fixed distance behind | S–M | ⚪⚪ | B47 (B51 better) | To do |
| B44 | Collision physics | Run the balls together at known speeds; compare both accelerometers' jolts | S–M | ⚪⚪ | B47 | To do |
| B45 | Side-by-side race | Race the track with both balls; positions, laps, boost-pad post-its | S–M | ⚪⚪ 📷 | B51 | To do |
| B46 | Tag | "It" passes on touch (camera + both collisions); heartbeat rumble for the chaser | S–M | ⚪⚪ 📷 | B51 | To do |
| B47 | **Multi-robot core** | One object per robot (connection, sensors, position, heading, boost); two Connect clicks; names and colours | M | ⚪⚪ | — | In review (branch `feature/multi-robot-B47`) |
| B48 | **Input layer + Controllers panel** | Every input (keys, pad, each gamepad, tilt, held ball, SpaceMouse) is a source bound to a robot; panel with live sticks, assignment, rumble test | M | 🎮 | — | In review (branch `feature/input-layer-B48`; the held ball and SpaceMouse join when they're built) |
| B49 | Sofa mode | Everything works from the controller (D-pad menus, full screen), ready to cast to a TV | M | 🎮 | — | To do |
| B50 | Y = "Claude, help" | Claude parks, returns to start or lines up a throw, then hands back control | M | 🎮 🤖 📷 | — | To do |
| B51 | **Two-colour camera tracking** | Track two LED colours at once; a calibration (or calibration + auto-aim) per robot | M | ⚪⚪ 📷 | B47 | To do |
| B52 | Two-robot simulator | Two mock robots, two coloured balls in the fake webcam, fake gamepads, for testing everything | M | — | B47 | To do |
| B53 | Instructor mode | An instructor controller can stop any ball, set speed limits and take over | M | 🎮🎮 | B48 | To do |
| B54 | Two-robot scripts | The Script tab drives both: `robots.a.roll(…)`, `robots.b.driveTo(…)`, `both(…)` | M | ⚪⚪ | B47 | To do |
| B55 | Formation driving | Both balls drive a shape together (parallel lines, crossing figure-of-eight) | M | ⚪⚪ | B47 | To do |
| B56 | Synchronised dance | Beat detection from music; both balls move and flash in time | M | ⚪⚪ | B47 | To do |
| B57 | Shared map exploration | Both balls explore; bumps and paths go onto one map | M | ⚪⚪ | B47 (B51 better) | To do |
| B58 | Held ball: flick to throw | A flick of the held ball throws in curling; flick harder for more power | M | ⚪⚪ ✋ 📷 | B41, B60 | To do |
| B59 | Held ball: copy a hand-rolled path | Roll the held ball across a table; the runner copies the path (experiment) | M | ⚪⚪ ✋ | B41 | To do |
| B60 | Two-ball curling | Both stones stay on the floor, so knock-outs are possible; camera scores | M | ⚪⚪ 📷 | B51 | To do |
| B61 | Sumo | Push the other ball out of a ring; RB shove with a cooldown; camera judges "out" | M | ⚪⚪ 📷 | B51 | To do |
| B62 | Light cycles | Each ball leaves a trail in the video; cross any trail and you're out | M | ⚪⚪ 📷 | B51 | To do |
| B63 | Territory painting | Each ball paints the floor in its colour; the bigger area after 60 s wins | M | ⚪⚪ 📷 | B51 | To do |
| B64 | Capture the post-it | Touch the other side's flag and get home without being tagged | M | ⚪⚪ 📷 | B51 | To do |
| B65 | Simon says for two | Colour pads; both race to repeat the sequence | M | ⚪⚪ 📷 | B51 | To do |
| B66 | Convoy | Stay within 20 cm behind the leader without touching; scored by the camera | M | ⚪⚪ 📷 | B51 | To do |
| B67 | Pass the parcel | Carry a virtual parcel between post-its; hand it over only by touching | M | ⚪⚪ 📷 | B51 | To do |
| B68 | Claude plays player two | Claude drives its own ball by sight in turn-based games (curling, treasure hunt, golf) | M | ⚪⚪ 🤖 📷 | B51, B13 | To do |
| B69 | Referee and commentator | Claude watches two players, calls close tags, keeps score and commentates | M | ⚪⚪ 🤖 📷 | B51 | To do |
| B70 | Held ball: gestures | Draw a circle, square or zig-zag in the air; the runner drives it | M–L | ⚪⚪ ✋ | B41 | To do |
| B71 | Football | A light third ball and two post-it goals; the camera tracks it and counts goals | M–L | ⚪⚪ 📷 | B51 | To do |
| B72 | Claude in fast games | Claude sets a strategy every few seconds; a built-in routine drives Claude's ball in between; difficulty levels | M–L | ⚪⚪ 🤖 📷 | B68 | To do |
| B73 | Herding | Both balls push a light object into a goal together | L | ⚪⚪ 📷 | B51, B42 | To do |

## Quick starts

- **Start today, one robot and one Xbox controller:** B01–B11. All are small, and they make the controller properly good.
- **The three foundations:** **B47** (multi-robot core), **B48** (input layer) and **B51** (two-colour tracking) unlock almost everything else. B47 first.
- **The fastest route to "wow" with two robots:**
  1. B47 → B41 (held ball steers the other) → B14 (bumper cars), with no camera needed.
  2. Then B51 → B46 (tag) or B60 (two-ball curling).
- **Testing:** do B52 (two-robot simulator) straight after B47, so each later item can be tested without hardware.
