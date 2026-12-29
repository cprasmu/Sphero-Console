# Changelog

## 1.9 (build 10)
Two robots, Xbox controllers, bumper cars and the held ball. In detail:

### Held ball steers the other (backlog B41)
- **Held ball** in the Controllers card: pick the ball you'll hold, and tilting it drives the other ball. Tilt away to go forward, sideways to turn; hold it level to stop. **Full speed at** sets the tilt for full speed (25° by default), and there are Flip ↔ / ↕ boxes.
- The held ball's stabilisation turns off (so its motors don't fight your hand), its tail light comes on (hold it with the tail light facing you), and it streams tilt and the accelerometer every 50 ms. **Set forward** makes the way you're holding it "level".
- **Safety:** dropping the held ball (free fall), a hard knock, or losing its signal stops the other ball until you press Set forward again. Nothing can drive the ball in your hand: not the keys, a controller, a script or Claude. A live dot shows where you're steering.
- Found on the real robots: a Mini can refuse "stabilisation off" (bad command id). Then its motors are switched off with a raw-motor stop instead, and the tail light and fast tilt stream still happen (before, the refusal stopped them). A jolt now needs 6 g, since 4 g fired just picking the ball up. Forward/back was reversed for a ball held with its tail light toward you: tilting the far side down is now forward. A **Smoothing** setting (6 of 9 by default) steadies the steering, which felt a little twitchy left to right, and a **Dead zone** setting (about 5.5° by default, a little more than before) sets how far you can tilt before the other ball moves.
- Choosing "Hold: nothing" gives the ball its stabilisation, tail light and usual sensors back. Either robot can be the held one.
- The Robots card shows "driven by held Green"; new `spheroAgent.heldBall()`.
- **The header lists every connected robot**, each with its colour, and **Sleep** and **Disconnect** now act on all of them.
- The simulator can tilt and drop a ball (`__bots[i].pitch`, `.roll`, `.acc`), and records stabilisation and sleep. New `tests/held_ball_test.py`.

### Bumper cars (backlog B14)
- A new **Bumper cars** tab for two robots, no camera needed. Each ball's light shows its lives (1, 2, 3 or 5): bright when full, dimmer as they go, blinking on the last one.
- A hit counts when both balls report a collision within about a quarter of a second, so walls don't count. The faster ball (its measured speed just before the bump) wins and the slower one loses a life; at about the same speed it's head-on and both do. A **Hard hit** setting sets how fast the faster ball must be going.
- After a hit the ball that was hit blinks white and nobody can be hit for 1.5 s. A 3-2-1 countdown starts each game. The winner's light flashes rainbow, and wins are counted.
- The tab shows each player's hearts, wins and what drives it, plus the last hits ("Blue rammed Green (64 vs 3 cm/s)"). **Keys → 1st robot, controller → 2nd** sets up two players with one controller.
- Rumble: the rammer's controller buzzes; the winner and loser feel the end. The controller's A doesn't stop a running game.
- Fixed (found on the real robots): a SpaceMouse receiver showed up as "controller 1" and was paired to robot A. Only gamepads with the standard (Xbox-style) layout are controllers now; others are listed in the Controllers card as ignored.
- New `spheroAgent.bumperCars()`. The simulator's two robots now bump into each other (both get a collision, and the one that was hit is knocked back), and `__collide(i)` fakes a wall hit. New `tests/bumper_test.py`.

### Claude drives either robot (backlog B13)
- Every `spheroAgent` call takes an optional robot as its last argument: `'a'`, `'b'` or the robot's name. Without one, calls act on robot A as before.
- On robot B Claude can use `status`, `getSensors`, `roll`, `spin`, `setColor`, `setTailLight`, `setForward` and `stop`, and it can drive both robots at the same time. The map, autopilot, camera driving, curling and scripts stay with robot A for now, and say so if asked for robot B.
- STOP, Space, any controller's B, or driving robot B by hand interrupts Claude on it. `stop('b')` stops only robot B.
- `look()` lists both robots; robot B comes with its own position estimate until the camera can track two colours (B51).
- New `setForward(robot)`; `robots()` says whether Claude is driving each robot. New `tests/agent_robots_test.py`.

### Input layer and Controllers card (backlog B48)
- A new **Controllers** card lists every input: each Xbox controller, the keyboard, the on-screen pad and phone tilt. For each one you choose what it drives: **Follows Drive this** (the robot picked in the Robots card or with Tab), a particular robot, or **Nothing**. Your choices are remembered.
- **Two controllers drive two robots:** with two controllers and two robots connected, controller 1 drives robot A and controller 2 the other, both at once. Each controller has its own mode (Arcade, Racing, Tank), turbo meter, aim and spins.
- Each controller has a live picture (both sticks, LT/RT, A B X Y and its turbo meter) and a **Rumble test** button, so you can tell which is which.
- Rumble goes to the controller that should feel it: a bump buzzes the controller driving that robot; coins, laps, fences and low battery are robot A's.
- A dropped controller stops only the robot it was driving.
- STOP, Space and any controller's B still stop every robot. After a STOP, a stick that's still held doesn't restart the robot: let go first.
- The Robots card says what drives each robot ("driven by keys, controller 1").
- **Aiming sets forward by itself:** after turning the ball with the controller's right stick, letting go (or starting to drive) makes that way forward, like the Sphero app. Driving after moving the Aim slider does the same. Before, you had to click the right stick or press Set as forward, or the left stick was off by the angle you'd turned.
- Fixed: a robot's **Set forward** button (and R3) on robot A worked on the robot shown in the details panels instead.
- New `spheroAgent.bindInput(source, robot)`; `controller()` lists every controller and what the inputs drive. The simulator has a second controller (`__pad2`), and there's a new `tests/controllers_test.py`.

### Two robots (backlog B47)
- **Connect another** now adds a second Mini instead of replacing the first.
- A new **Robots** card lists each robot: name and colour (both editable, and remembered per robot), battery, position, **Drive this**, Identify, Set forward, Disconnect/Reconnect.
- The pad, keys, Xbox controller (all modes) and phone tilt drive the robot you pick. The second robot gets the same start-up boost, its own heading and its own sensor stream.
- **Show details** on a robot's row makes the Power, Device, Sensor stream, 3D orientation, Collision and Link health panels show that robot, with a coloured badge in each panel's title. The second robot streams the same sensors as the first.
- The **Aim & lights** (aim, set forward, colour, tail light, stabilisation) and **Motor test** panels act on the robot picked with Show details. LED modes and reactions stay with robot A for now.
- **Tab** swaps which robot you drive. Space stays STOP for both.
- Fixed: a robot left aiming (Aim slider moved without pressing Set as forward) could not be driven. Steering it now ends the aiming, and so does moving the panels to the other robot.
- **Colours are exclusive:** a colour too close to another robot's is refused, whether from the panel, the Robots card, the controller's X button or a script. On connect, a robot whose usual colour is taken gets a spare one.
- STOP, Space and B stop both robots. Picking a robot that's already connected is refused. If the second robot disconnects, the controls go back to robot A.
- Robot A keeps every existing feature (autopilot, map, camera, games, scripts, Claude).
- New `spheroAgent.robots()`. The simulator now has two robots (`__bots[0]`, `__bots[1]`), and there's a new `tests/multi_robot_test.py`.

### Xbox controller (backlog B01-B11)
- **Camera director (B10):** click the left stick, then the right stick pans and the D-pad ▲▼ zooms every camera view (the Camera panel, Camera games and What Claude sees). Clicking the right stick resets the view. A 🎥 badge shows the zoom.
- **Curling with the controller (B11):** on your turn the right stick aims (LB for fine aim). Hold A to charge: the power sweeps up and back down while the rumble builds. Let go to throw. A no longer stops a running camera game.
- Proper Xbox controller support, with a Controller box in the Drive panel and a help overlay (Menu button).
- **Driving modes:** Arcade (point the way), Racing (RT throttle, LT brake and reverse, stick steers) and Tank (one stick per motor). The View button switches between them.
- **Buttons:**
  - LB precision (a third of the max speed)
  - RB turbo with a refilling meter
  - right stick turns on the spot, and clicking it sets forward
  - B stops (holding it keeps the ball stopped)
  - A presses the open Play tab's main button
  - X changes the light colour
  - D-pad ▲▼ max speed
- **Macro pad:** hold View and press ◀ or ▶ to record a move, then tap ◀ or ▶ to replay it.
- **Drift tricks:** a quick LT tap while turning spins the ball. Tick Tricks to score spins and combos.
- **Rumble feedback** for bumps, fences and the picture edge, coins, laps, going off the track, and low battery.
- **Safety:** if the controller disconnects, the ball stops. A hidden tab never keeps driving on an old stick position.
- New `spheroAgent.controller()`, a fake controller for the simulator, and `tests/gamepad_test.py`.

## 1.8 (build 9)
- Curling: the game checks which way the ball faces before the first throw, so throws go where they're aimed even after a page reload.
- Curling: longer push (1.3 s), so throws can reach about a metre on carpet.
- Curling: each throw quietly corrects the heading if the ball went a bit off its aim.

## 1.7 (build 8)
- New camera game: **Curling**, against Claude or another person.
- Camera tracking ignores sudden jumps to bright reflections elsewhere in the picture.
- "What Claude sees": a switch for the grid numbers.

## 1.6 (build 7)
- **Keep the ball in view:** the edge of the camera picture acts as a fence, so the ball can't roll out of sight. On by default.
- **What Claude sees:** an annotated camera view with a centimetre floor grid and numbered coloured objects. New agent calls `look`, `objects`, `goTo`, `goToObject` and `route`.

## 1.5 (build 6)
- Camera games: Coin collector, Race track (checkpoints, lap timer, ghost and autopilot lap), Follow me.

## 1.4 (build 5)
- Better driving with the camera: steer by camera (slip correction), click to go, draw a route on the video, auto-aim, fences.

## 1.3 (build 4)
- Heading offset: setting a new "forward" rotates the map, and a self-check keeps it right.

## 1.2 (build 3)
- Robust camera calibration (outliers dropped, per-spot errors shown); a fix for the sensor stream after a stray sample.

## 1.1 (build 2)
- Optional webcam: track the ball, calibrate the floor, show drift.

## 1.0
- First Mac app and installable web app: driving, diagnostics, autopilot, obstacle map, record and replay, tilt game, scripts, start-up boost, Claude control.
