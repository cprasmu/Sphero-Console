# Sphero Console: drive and explore your Sphero Mini

A free app for the **Sphero Mini**. It connects straight to the robot over Bluetooth through Google Chrome, with no Sphero account needed.

## What you need
- A Sphero Mini, charged.
- **Google Chrome** (or Microsoft Edge) on a Mac, Windows PC, Chromebook or Android device.
- Optional: any USB webcam that can see the floor, for the camera features and games.

## Quickest: online
Open **https://cprasmu.github.io/Sphero-Console/** in Chrome or Edge. That's it: no download, and it works offline after the first visit.

## On a Mac
1. Drag **Sphero Console** (in the `app` folder) into your Applications folder. If it won't open, ask Claude to give you the zipped Mac app. It can make one from this kit.
2. The first time, **right-click it → Open → Open**. macOS asks this because the app isn't from the App Store.
3. Tap or shake your Mini to wake it, click **Connect** and choose your robot (its name starts with `SM-`).

## On anything else
Open `app/web/index.html` in Chrome or Edge, then click **Connect**.

## First thing to do
Press **Calibrate for this surface** in the Drive panel. It takes about 20 seconds, and it teaches the app how hard to push your ball on your floor. Carpet needs a lot more than a wooden floor. Do it again whenever you change floors.

## Then try
- **Drive** with the pad or the W A S D keys. **STOP** or the Space bar stops everything.
- **Play → Autopilot:** draw a route or pick a shape, and the robot follows it using its own position sensor.
- **Play → Autopilot → Explore:** it bounces around the room and draws a map of what it hits.
- **Play → Tilt game:** pick the ball up and use it as a controller.
- **Play → Script:** program it with simple commands, with examples included.

## With a webcam (optional)
1. Point the webcam down at the floor, as high as you can.
2. In the **Camera** panel, press **Turn on camera**, then **Calibrate camera**. The ball drives a small square so the app can learn the floor. Do it again only if you move the camera.
3. Then the app knows where the ball really is:
   - **Click on the video** to send the ball there, or draw a route for it.
   - **Draw fences** it won't cross.
   - It **keeps the ball inside the picture** so it can't get lost.
4. **Play → Camera games:**
   - **Coin collector:** drive over coins that appear on your real floor, against the clock.
   - **Race track:** draw a track on the floor and race laps, against your own ghost or the autopilot.
   - **Follow me:** the ball chases a coloured card or toy.
   - **Curling:** put a post-it on the floor as the target. Drag from the ball to aim, where a longer drag is harder. The ball gets one push, and the closest throw wins. Play a friend, or Claude.

Brightly coloured markers (pink, red, yellow or green) work best with the camera. Avoid blue.

## Letting Claude drive it
If you use Claude with the **Claude in Chrome** extension, add this kit as a skill in Claude and ask it to take control of your Sphero. Claude will walk you through it. With the camera on, Claude can even look at the floor and drive to things it sees, or play curling against you. You'll stay in charge: it can't do anything until you tick **Allow Claude to control**, and STOP always works.
