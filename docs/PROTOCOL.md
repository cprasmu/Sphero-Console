# Sphero Mini protocol notes (Sphero API v2 over Bluetooth LE)

What the console uses, as confirmed on a real Sphero Mini (firmware 7.x).

## Connecting

- **Discovery:** the robot's name starts with `SM-`.
- **API service:** `00010001-574f-4f20-5370-6865726f2121`. The API characteristic is `00010002-574f-4f20-5370-6865726f2121` (write and notify).
- **Unlock first:** before anything else, write the ASCII string `usetheforce...band` to the anti-DoS characteristic `00020005-574f-4f20-5370-6865726f2121` (service `00020001-…`).
- **Chunked packets:** notifications arrive in small chunks, so reassemble packets by their start and end bytes.

## Packets

```
8D  flags  [tid]  [sid]  did  cid  seq  [err]  data…  chk  D8
```

- **Flags:**
  - 0x01 is a response.
  - 0x02 requests a response.
  - 0x08 resets the inactivity timer.
  - 0x10 and 0x20 mean a target ID or source ID byte is present.
- **Escaping:** the bytes `8D`, `AB` and `D8` inside a packet are sent as `AB` followed by `(b & 0x77)`.
- **Checksum:** `~(sum of flags … data) & 0xFF`.
- **Responses** echo `did`, `cid` and `seq`, and carry an error byte. Error 2 ("bad command id") just means that command isn't supported on this model.

## Commands used

| Device (did) | cid | Command | Data |
|---|---|---|---|
| 0x10 API | 0x00 | echo | anything |
| 0x11 System | 0x00 / 0x01 / 0x03 / 0x06 | app version · bootloader · board revision · MAC | — |
| 0x13 Power | 0x03 | battery voltage | reply: uint16 / 100 = volts (single-cell LiPo, about 3.5–4.2 V) |
| 0x13 Power | 0x04 · 0x0D · 0x01 | battery state · wake · sleep | — |
| 0x16 Drive | 0x07 | roll | `[speed 0–255, headingHi, headingLo, flags]` (flags 0 = forward) |
| 0x16 Drive | 0x06 | reset heading (current direction becomes 0°) | — |
| 0x16 Drive | 0x0C · 0x01 | stabilisation · raw motors | — |
| 0x18 Sensor | 0x00 | streaming mask | `[intervalHi, intervalLo, count, mask×4]` |
| 0x18 Sensor | 0x0C | extended streaming mask (gyro) | `[mask×4]` |
| 0x18 Sensor | 0x02 (async) | streamed data | big-endian float32 values in mask-bit order, high bit first, then the extended values |
| 0x18 Sensor | 0x13 | reset locator | — |
| 0x18 Sensor | 0x11 · 0x12 | collision detection config · collision event (async) | `[method 1, t, t, t, t, deadTime]`. Use the same value for all four thresholds, because published sources disagree about their order. |
| 0x1A IO | 0x0E | LEDs | `[maskHi, maskLo, values…]`: mask 0x000E = main RGB, 0x0001 = tail light |

## Sensor masks (Mini)

| Group | Mask bits |
|---|---|
| Quaternion | 0x02000000… |
| Attitude (pitch, roll, yaw) | 0x40000, 0x20000, 0x10000 |
| Accelerometer | 0x8000, 0x4000, 0x2000 |
| Acceleration magnitude | 0x200 |
| Locator (x, y) | 0x40, 0x20 |
| Velocity (x, y) | 0x10, 0x08 |
| Speed | 0x04 |
| Gyro (extended mask) | 0x2000000, 0x1000000, 0x800000 |

Notes on the values:
- **Locator** values × 100 = centimetres.
- **The locator keeps its own axes:** "reset heading" doesn't rotate them, so the console tracks a heading offset itself.
- **Bad samples:** now and then a streamed sample has the wrong size. Ignore it rather than changing how you parse the stream.

## Practical numbers (real Mini)

- **Carpet:** a Mini needs a speed of about 110 to break away from rest on carpet, but keeps rolling down to about 60. Hence the start-up boost: a short kick at about 120, then never below about 70.
- **IMU at rest:** the gyro bias is about 0.03 °/s, the accelerometer reads about 1.0 g, and yaw drifts about 0.02° in 3 s.
- **Camera calibration** with a webcam mounted low and about a metre away: a typical error of 1.5–2 cm.
