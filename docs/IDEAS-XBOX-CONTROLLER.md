# Xbox controller: ideas

A collection of ideas for using **Xbox controllers** with the Sphero Console: one controller per ball, two controllers for two balls, and some ways to make the controller more than a joystick. It goes with [IDEAS-TWO-ROBOTS.md](IDEAS-TWO-ROBOTS.md). Ideas marked ⭐ are my own suggestions beyond the obvious.

Legend:
- 📷 needs the webcam
- 🤖 involves Claude
- 🛠 rough effort: S = an evening, M = a few sessions, L = a project in itself

---

## 1. What works today, and how to connect

The console already reads gamepads through Chrome's **Gamepad API**: the **left stick drives** and **B is STOP**.

1. Pair the controller with the Mac over Bluetooth:
   1. Hold the pair button on the top edge until the Xbox logo flashes quickly.
   2. Choose the controller in System Settings → Bluetooth.
   3. Xbox Series X|S controllers and the later Xbox One ones (with Bluetooth) work this way. The earliest Xbox One controllers (2013–2016) have no Bluetooth.
2. Open the console tab and **press a button**. Chrome only shows a gamepad to a page after a button press, and only to the **visible, focused** tab.
3. Afterwards, the Xbox console may take the controller back when it's switched on. Pair it with the Mac again if so.

---

## 2. A proper control scheme for one controller

Chrome gives Xbox controllers the "standard" layout:
- **Buttons:** 0 A, 1 B, 2 X, 3 Y, 4 LB, 5 RB, 6 LT, 7 RT (both triggers analogue, 0–1), 8 View, 9 Menu, 10 left stick click, 11 right stick click, 12–15 D-pad up, down, left, right.
- **Axes:** 0/1 left stick, 2/3 right stick.

### Driving modes (switch with the View button)

| Mode | Feel | Controls |
|---|---|---|
| **Arcade** (default) | Like the on-screen pad | Left stick points where to go; push further to go faster. |
| **Racing** | Like a driving game | **RT** throttle, **LT** brake (and reverse when stopped), **left stick** steers by turning the heading continuously. |
| **Tank** ⭐ | Each side controlled separately | **Left stick up/down** drives the left motor, **right stick** the right motor (using raw motor control). Hard and fun, and it shows how the Mini actually moves. |
| **Precision** | Slow and careful | Hold **LB** to cut the maximum speed to a third, for lining up curling throws or parking on a post-it. |

### Proposed button map

| Button | Action |
|---|---|
| **B** | STOP (as now), always |
| **A** | Confirm / start a game / throw in curling |
| **X** | Cycle LED colour (outside camera games) |
| **Y** | Ask Claude for help (see section 5) 🤖 |
| **RB** | Boost: a burst at full speed, with a cooldown |
| **LB** | Precision mode while held |
| **Right stick** | Turn on the spot / aim. Clicking it sets "forward" (like the Aim panel). |
| **D-pad** | Choose an autopilot shape or a saved macro; up/down changes the max speed |
| **Menu** | Pause / resume the current game |
| **View** | Switch driving mode |

### Rumble feedback ⭐

Chrome can make Xbox controllers vibrate (`gamepad.vibrationActuator.playEffect('dual-rumble', …)`); test this on the Mac. Some ideas:
- **Bumps:** a short thud when collision detection fires, stronger for harder hits.
- **Edges:** a gentle buzz when a fence or the edge of the camera picture stops the ball.
- **Games:**
  - a little tick for each coin collected
  - a "da-dum" for a new best lap
  - a long buzz when you go off the track
- **Curling:** the rumble **builds while you charge a throw** (hold A), so you can feel the power.
- **Hot and cold** ⭐: in a treasure hunt, the rumble gets stronger as the ball gets closer to the hidden spot. You find it by feel, without looking at the screen. 📷
- **Warnings:** a double pulse for the robot's battery running low, or the camera losing the ball.

---

## 3. Two controllers, two balls

Chrome reads several gamepads at once, so each player gets a controller and a ball.

### Pairing players with balls

- **Claiming a ball** ⭐: press **A** on a controller and the next unclaimed ball **flashes its team colour**, while that controller rumbles. Press A again to confirm, or **X** to pick the other ball instead. No mouse needed.
- **Colours:** each player's colour shows everywhere: the ball's LED, the on-screen markers, the score and the trails.
- **Identical controllers:** two Xbox controllers look identical to Chrome, so players are told apart by the order they claimed in, not by name.
- **Dropped controller:** if a controller disconnects or its batteries die, its ball **stops at once** and flashes until the controller is back.

### Head-to-head games

These are the same two-player games as in the two-robots document, with controller-specific twists:

| Game | Controller twist | Needs |
|---|---|---|
| **Sumo** | RB gives a shove (a short full-power burst) with a 3 s cooldown, shown as a charge bar. Rumble when you're near the edge of the ring. | 📷 🛠 M |
| **Tag** | The player who is "it" feels a heartbeat rumble that speeds up as they get closer. The runner feels a warning buzz. | 📷 🛠 M |
| **Bumper cars** | Each hit is felt by both: a strong rumble for the one hit, a light one for the hitter. Lives are shown on the ball's LED. | 🛠 S (no camera) |
| **Side-by-side race** | Racing mode with RT/LT. A boost pad (a post-it) on the track gives a free boost when you drive over it. | 📷 🛠 M |
| **Two-ball curling** | Hold A to charge, feel the power build, let go to throw. Aim with the right stick in precision mode. | 📷 🛠 M |
| **Light cycles** | Racing mode only, so you can't stop dead. RB gives a short speed burst. | 📷 🛠 M |
| **Coin battle** | Coins shared between both players, with a 3-point "golden coin" that triggers a rumble on both controllers when it appears. | 📷 🛠 S |
| **Hot potato** | Whoever holds the "bomb" feels a ticking rumble that speeds up. | 🛠 S |

### Co-operative and party modes ⭐

- **Two pilots, one ball:** one player steers (left stick) while the other controls the speed (triggers). It's chaotic, and it needs real teamwork for the race track. 🛠 S
- **Swap!:** every 20–30 seconds the controllers **swap balls** without warning (a rumble and a colour flash show it's happened). It's great in tag. 🛠 S
- **Mirror match:** both controllers drive both balls, but one ball is mirrored. Can you keep both on the race track at once? 🛠 S
- **Convoy:** one player leads and the other must stay within 20 cm behind without touching. The camera measures the gap and scores how long you stay "in formation". 📷 🛠 M
- **Pass the parcel:** both balls must carry a "parcel" (a virtual token shown on the LED) between post-its. You can hand it over only by touching. 📷 🛠 M

### Instructor mode ⭐ (for children or beginners)

- **Two-tier controllers:** the "instructor" controller (claimed first, or marked as instructor) can:
  - **stop any ball**
  - **set a speed limit** for each player (D-pad)
  - **take over** a ball by holding LB, then hand it back
- **Practice:** a learner can play the games safely while someone else keeps a hand on the brakes.

---

## 4. Beyond driving ⭐

- **No mouse needed (sofa mode):** a big-screen view where everything works from the controller. The D-pad moves through menus, A selects, and the camera games are shown full screen. Cast the Chrome tab to a TV and play from the sofa. 🛠 M
- **Draw a route with the stick:** in the camera view, the right stick moves a cursor over the floor. A drops a waypoint, X undoes it, and RT drives the route. That's the existing "draw a route" without a mouse. 📷 🛠 S–M
- **Camera director:** the right stick pans and zooms the camera view (handy with "What Claude sees" open), and clicking the stick resets it. 📷 🛠 S
- **Macro pad:** record a move (hold View + A), save it to a D-pad direction, and play it back with a tap. Make a "wiggle", a "victory spin" or a "parking manoeuvre". 🛠 S
- **Turbo meter:** boosts drain a meter that refills slowly, shown on screen and by the LED's brightness. This adds strategy to every game. 🛠 S
- **Drift tricks:** a quick LT tap while turning throws the ball into a spin ("doughnut"). Score tricks in a "trick mode". 🛠 S
- **Accessibility:** the **Xbox Adaptive Controller** works through the same Gamepad API, so the same mapping supports big buttons and switches. A one-button mode could work too, with the ball steering automatically while the button means "go". 🛠 S–M

---

## 5. With Claude 🤖

- **Y = "Claude, help":**
  - park on the nearest post-it
  - come back to the start
  - line up the curling throw for me

  Claude looks through the camera and does it, then hands control back. 🤖📷
- **Claude plays player two:** you on an Xbox controller and Claude driving the second ball by sight. Turn-based games suit this best (curling, treasure hunts, golf). For fast games, Claude can set a strategy that a built-in routine carries out. 🤖📷
- **Referee and coach:** Claude watches two controller players, calls close tags, keeps a running commentary, and afterwards suggests better racing lines from the recorded laps. 🤖📷
- **Learn my moves:** you record a move with the controller and give it a name. Claude can then use it in its own play ("do the wiggle when you win"). 🤖

The controller is your input to the page; Claude can't hold one. But when Claude is connected to the page it can read the controller state through the page, so games can involve both.

---

## 6. Technical notes

- **Input layer:**
  - Make each input a separate "source": keyboard, on-screen pad, each gamepad (by its `gamepad.index`), phone tilt, the held-ball controller, the SpaceMouse.
  - **Bind each source to a robot.**
  - The current `pollGamepad()` reads only the first gamepad; it becomes one reader per connected pad.
- **Polling:** read the gamepads once per frame in the existing render loop. Use `gamepadconnected` and `gamepaddisconnected` events to update the Controllers panel.
- **Focus:** Chrome only gives gamepad input to the **visible, focused tab**. If the console is in Claude's tab-group window, that window needs to be in front while you play.
- **Dead zones:** use about 0.15 on the sticks, and a small one on the triggers. Allow per-controller calibration in case of stick drift.
- **Not available:** Xbox controller battery level isn't reported by the Gamepad API, and the Xbox (guide) button is usually kept by the operating system.
- **Rumble:** check `gamepad.vibrationActuator` before using it, and fall back silently if it's missing. Keep effects short, because each one competes with the next.
- **Two controllers + two balls + camera:** that's two Bluetooth controllers and two Bluetooth robots on one Mac at once. It should be fine, but it's worth measuring the latency once with everything running.
- **A Controllers panel:**
  - lists connected pads, with a live picture of both sticks and the triggers
  - shows which ball each pad drives and lets you change it
  - has a rumble test button and a driving mode picker
- **Simulator:** Playwright can fake gamepads by overriding `navigator.getGamepads()`, so the controls can be tested without a controller.

---

## 7. A possible order

| Step | What | Why |
|---|---|---|
| 1 | Better single-controller scheme: arcade + racing modes, the button map, rumble on bumps | Quick, and every later idea builds on it |
| 2 | Input layer + Controllers panel (sources bound to robots) | Needed for two players, the SpaceMouse and the held-ball controller too |
| 3 | Two controllers → two balls, with claim-a-ball pairing | The main goal |
| 4 | Bumper cars + hot potato (no camera) | Instant two-player fun |
| 5 | Sumo, tag, side-by-side race, two-ball curling (camera) | The best games |
| 6 | Party modes (two pilots, swap!, mirror match) and instructor mode | Cheap to add once 2–3 exist |
| 7 | Sofa mode, stick route drawing, macro pad, Claude's Y button | Polish and extras |

## Questions to think about

- **Your controllers:** which do you have? A Series X|S controller, or an older Xbox One one? And will you have **two**?
- **Players:** who'd play? Adults, children (instructor mode), or mostly you vs Claude?
- **Living room:** would you like to play from the sofa on the TV (sofa mode), or at the desk?
- **Driving feel:** do you prefer "point where to go" (arcade) or "throttle and steer" (racing) as the default?
