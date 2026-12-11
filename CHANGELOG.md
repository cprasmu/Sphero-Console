# Changelog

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
