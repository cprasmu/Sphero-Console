# Two Sphero Minis: ideas

This is a collection of ideas for what a second Mini makes possible in the Sphero Console, written to think about rather than as a plan. Each idea notes what it needs:
- 📷 the webcam
- 🤖 Claude
- 🛠 a rough effort: S = an evening, M = a few sessions, L = a project in itself

Everything here builds on what the console already does: Web Bluetooth driving, sensor streaming, the autopilot, collision detection, camera tracking and calibration, fences, the games, and Claude control through `window.spheroAgent`.

---

## 1. One ball as the controller for the other

**Short answer: yes, and it's one of the best things a second ball unlocks.** The console already has a **Tilt game** that streams a Mini's attitude (pitch, roll and yaw) while you hold it. With two balls, the held one (the **controller**) steers the other one (the **runner**) on the floor.

### How it could feel

1. **Tilt to drive (joystick mode).** Tilt the controller the way you want the runner to go: tilt further for faster, hold it level to stop. This is the most natural mode.
2. **Car mode.** Tip it forward or back for throttle, and twist it like a steering wheel to steer. Good for racing on the track game.
3. **Puppet or mirror mode.** Turn the controller in your hand and the runner turns on the spot to face the same way. Nice for aiming before a curling throw or a push.
4. **Flick to throw (curling and bowling).** A quick flick forward is measured by the accelerometer: flick harder to throw harder. This replaces dragging on the screen.
5. **Shake and tap.** A shake gives a boost or a "jump" (a short kick at full speed). A tap, using collision detection on the held ball, works as the STOP button or a fire button in games.
6. **Gestures.** Draw a circle in the air with the controller and the runner drives a circle; draw a square for a square, a zig-zag for a zig-zag. This starts with a few simple gestures recognised from the IMU, not exact shape tracing.

### Feedback through the controller

The held ball isn't only an input. It can also show and *feel* what's happening to the runner:
- **Light:**
  - Its LED copies the runner's colour or game status: red when it's out of the camera picture, flashing on a collision, low battery, and "your turn" in curling.
  - The **tail light** marks the controller's "front", so you know which way is forward in your hand.
- **Buzz (to try):** a very short pulse of the controller's motors can be felt in the hand. That's a cheap "rumble" when the runner bumps into something or touches a fence.

### Setting it up

- **Roles:** after connecting both robots, pick which one is the controller, for example "SM-3436 → controller". The controller's stabilisation is switched off automatically, so its motors don't fight your hand, and it streams attitude quickly (about 50 ms).
- **Calibrating:** hold the controller with its tail light towards you, press "Set forward", or tap it, and that becomes "straight ahead" for the runner.
- **Safety:** if the controller is put down or dropped (a big jolt, or it lies still for a few seconds), the runner stops. STOP and Space still stop everything.

### Technical notes and open questions

- **Latency:** there are two Bluetooth hops through the page (controller → page → runner), probably 60–150 ms in total. That should feel fine for driving and is worth measuring. Streaming only the attitude and accelerometer keeps it fast.
- **Battery:** a held ball streams all the time, which uses more battery. Sleep it when the game ends.
- **Hand-rolled ball (experiment):** does the Mini's position counter still work when it's rolled by hand with stabilisation off? If so, rolling the controller across a table could make the runner copy the same path on the floor.
- **Hardware needed:** this needs **no camera** (📷 optional). That makes it a good first two-robot feature. 🛠 S–M.

---

## 2. Two-player games (you vs a friend, or you vs Claude)

All of these assume the camera can tell the two balls apart by LED colour (for example magenta and green), and that each ball has a coloured "team" marker on the screen.

| Game | How it works | Needs |
|---|---|---|
| **Two-ball curling** | Real curling: both balls stay where they stop, so you can knock the other one away from the post-it. Closest wins, scored by the camera. | 📷 🛠 M |
| **Sumo** | Mark a ring on the floor with tape, or draw it as a fence. Push the other ball out. The camera judges "out", and collision detection shows who hit harder. | 📷 🛠 M |
| **Tag** | One ball is "it" (red). Touching the other one (the camera sees them meet, and both report a collision at the same moment) passes "it" over. Whoever is "it" for the least time wins. | 📷 🛠 S–M |
| **Light cycles** | Each ball leaves a coloured trail drawn on the floor in the video. Cross any trail and you're out. Mostly drawing; the camera does the rest. | 📷 🛠 M |
| **Territory painting** | Each ball "paints" the floor under it in its colour (in the video). After 60 seconds, the bigger area wins. Driving over the other colour paints it back. | 📷 🛠 M |
| **Side-by-side race** | Race the existing track with both balls at once, with lap counts and positions on screen. | 📷 🛠 S |
| **Football** | Use a light ball (ping-pong or foil) and two post-it goals. The camera tracks the third ball and counts goals. | 📷 🛠 M–L |
| **Capture the post-it** | Each side has a "flag" post-it. Drive onto the other side's flag and bring it home (virtually: touch it, then get back to base) without being tagged. | 📷 🛠 M |
| **Hot potato** | A "bomb" timer lives on one ball (shown by its LED counting down) and passes over on a collision. Whoever holds it when the timer ends loses. | 📷 optional 🛠 S |
| **Bumper cars** | Each ball has 5 lives, shown by LED brightness. A hit with a big jolt takes a life from the ball that was hit; collision data from both balls shows who hit whom. | 🛠 S (no camera needed) |
| **Coin battle** | The existing coin collector with two balls: whoever collects more coins wins. | 📷 🛠 S |
| **Simon says, for two** | Colour pads on the floor: the console plays a sequence, both players race to repeat it, and the faster correct one wins. | 📷 🛠 M |

**Controls for two players:** one person on the keyboard and the other on a gamepad, the SpaceMouse, or the **held-ball controller** (section 1). Or both on phones: open the console on a phone and use its tilt steering.

---

## 3. You vs Claude

Claude already drives by sight. With two balls, Claude gets **its own ball** to play against you:
- **Opponent in any game above.** Claude reads the camera view (both balls, coins, the track) and drives its ball. 🤖📷
- **Difficulty levels:** "easy" Claude reacts slowly and makes mistakes, "hard" Claude plans routes. This can be tuned by how often Claude looks and how precise its moves are.
- **Goalkeeper:** Claude defends a goal (post-its) while you try to get your ball past it. 🤖📷
- **Referee and commentator:** Claude watches a two-player game between people, keeps score, calls disputed tags, and commentates. 🤖📷
- **Coach:** after a curling end or a race, Claude replays what happened (the history is already recorded) and suggests better lines or power. 🤖
- **Treasure hunt master:** Claude hides "treasure" at a spot it has seen in the picture and gives clues ("warmer, colder") while you drive. 🤖📷

**Practical note:** Claude acts through the Chrome extension, so each "look" takes a few seconds. Turn-based games (curling, treasure hunts, golf) suit Claude best. For fast games like tag, the page could run a simple built-in chase routine for Claude's ball, with Claude changing its strategy every few seconds: "cut the corner", "wait at the post-it".

---

## 4. Working together (co-operative and multi-robot behaviour)

- **Follow the leader / convoy:** drive one ball and the other follows its path, a fixed distance behind. It works with the camera, or roughly without it using both position counters. 📷 optional 🛠 S–M
- **Formation driving:** both balls drive a shape side by side (two parallel lines, a figure-of-eight where they cross without crashing, mirrored circles). 🛠 M
- **Synchronised dance:** pick a song, the page detects the beat (Web Audio), and both balls move and flash in time. Choreograph moves on a simple timeline. 🛠 M
- **Herding:** both balls push a light object (a paper cup or a cardboard box) together into a goal area. Hard, but a great robotics challenge. 📷 🛠 L
- **Relay:** one ball drives to a "baton" post-it, then the other starts from there. 🛠 S
- **Explore and map together:** both balls run the existing explore mode, and their bumps and paths go onto **one shared obstacle map**, giving twice the coverage. The camera ties their two coordinate systems together; without it, start them side by side and set "forward" on both. 🛠 M
- **Keep apart:** a guard so the balls never collide unless a game wants them to. Each ball becomes a moving keep-out fence for the other. Useful in every mode. 📷 🛠 S–M

---

## 5. Measurement and science

- **Two-ball drift test:** drive both balls the same route at the same time, and compare each ball's own position with the camera. Which one drifts more? Is it the carpet or the robot? 📷 🛠 S
- **Collision physics:** run the balls into each other at known speeds. Both accelerometers record the jolt, so you can compare peak forces and who "won", and estimate how bouncy they are. 🛠 S–M
- **Robot-to-robot differences:** compare their IMUs (gyro bias, noise), motors (breakaway speed on carpet: is the "calibrate surface" result the same for both?), batteries (discharge curves) and firmware. 🛠 S
- **Bluetooth limits:** how fast can two streams plus two drive loops go in one page? Measure the round-trip time per ball, and check whether one slows the other. 🛠 S
- **Latency of the held-ball controller:** measure "tilt → runner moves" using the camera and timestamps. 📷 🛠 S

---

## 6. Learning and fun extras

- **Two-robot scripts:** extend the Script tab so a script can drive both: `robots.a.roll(…)`, `robots.b.driveTo(…)`, `await both(…)`. It's good for teaching programming: race two of your own algorithms against each other. 🛠 M
- **Light shows:** two balls as two "pixels". Colour sweeps, police lights, traffic lights, and a visualiser of music volume. 🛠 S
- **Game-show buzzer:** two people each hold a ball, and the first to shake theirs buzzes in. The console runs the quiz, or Claude asks the questions. 🤖 optional 🛠 S
- **Morse or messaging:** tap a message on one ball and the other flashes it out. 🛠 S
- **Magic trick:** a hidden person (or Claude) "remote-controls" one ball with the held ball under the table, and it looks like the ball has a mind of its own. 🛠 S
- **Pet mode:** one ball "follows" the other around like a dog, keeping its distance, and gets "excited" (spins, flashes) when it catches up. 📷 🛠 S

---

## 7. What has to change in the console (the groundwork)

These changes are needed once, and they enable everything above:

1. **Multi-robot core:** each robot becomes its own object, with its own connection, sensor stream, position, heading offset, boost, LED and stabilisation. It needs:
   - a robot list
   - two Connect clicks (Chrome requires a person to pick each robot)
   - names and colours to tell them apart, for example "Magenta (SM-3436)" and "Green (SM-xxxx)"
2. **Choosing who drives what:** a picker or per-robot Drive panels, and the ability to assign the keyboard, gamepad, SpaceMouse, phone or held ball to a robot. STOP and Space stop both.
3. **Camera with two balls:** track two LED colours at once. Each robot also needs a calibration, or one shared calibration plus a quick auto-aim for the second ball, since each robot measures its position from its own start point.
4. **Claude API:** every `spheroAgent` call takes an optional robot (`'a'`, `'b'` or a name). `look()` reports both balls.
5. **Simulator:** two mock robots and two coloured balls in the fake webcam, so everything can be tested without hardware.
6. **Quick win while this is built:** two **tabs**, one robot each, already work today for driving and scripts, though not for the camera features.

---

## 8. A possible order

| Step | What | Why first |
|---|---|---|
| 1 | Multi-robot core + picker + "keep apart" | Everything depends on it |
| 2 | **Held-ball controller** (tilt, car mode, tap to stop, LED feedback) | Your idea, no camera needed, and the most surprising result |
| 3 | Bumper cars + hot potato | Two-player fun with no camera |
| 4 | Two-colour camera tracking | Unlocks the camera games |
| 5 | Two-ball curling, tag, side-by-side race | Re-use the existing games |
| 6 | Claude gets its own ball | You vs Claude |
| 7 | Light cycles, territory, follow the leader, formation, dance | Bigger and showier |
| 8 | Two-robot scripts, measurements, shared mapping | For tinkering and learning |

## Questions to think about

- **Robot names:** what's the second Mini's name (SM-…)? What colours should the two be, "home" and "away"?
- **Controllers:** which do you most want for player two: the held ball, a gamepad, a phone, or the SpaceMouse?
- **Who plays:** mostly you vs Claude, you vs a person, or the two robots co-operating?
- **Space:** is there enough room in the camera's view for two balls to move around? A ring for sumo needs roughly a 60–80 cm circle.
- **A third ball:** for football, would you want a ping-pong ball, a foil ball, or a third Mini?
