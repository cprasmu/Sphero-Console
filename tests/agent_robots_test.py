#!/usr/bin/env python3
"""Tests for Claude's robot parameter (backlog B13): every spheroAgent call can name a robot. Two simulated robots.

    python3 tests/agent_robots_test.py        # add --headed to watch, --chrome PATH to use an installed Chrome
"""
import argparse, asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke_test import serve, check, results, TESTS


async def main(args):
    httpd = serve()
    url = f'http://127.0.0.1:{httpd.server_address[1]}/index.html'
    async with async_playwright() as p:
        launch = {'headless': not args.headed, 'args': ['--no-sandbox']}
        if args.chrome:
            launch['executable_path'] = args.chrome
        browser = await p.chromium.launch(**launch)
        pg = await browser.new_page(viewport={'width': 1440, 'height': 1000})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.add_init_script('window.__walls = [-400, 400, -300, 400]')
        for f in ('mock_bluetooth.js', 'mock_gamepad.js'):
            await pg.add_init_script(path=str(TESTS / f))
        await pg.goto(url)
        await pg.evaluate('localStorage.clear()')
        await pg.reload()
        js, wait = pg.evaluate, pg.wait_for_timeout

        async def ev(expr):
            return json.loads(await js(f"(async () => {{ try {{ return JSON.stringify(await {expr}); }} catch (e) {{ return JSON.stringify({{ error: e.message }}); }} }})()"))

        async def bots():
            return await js('__bots.map(b => ({ x: +b.x.toFixed(1), y: +b.y.toFixed(1), s: b.cmdS, raw: b.raw || null }))')

        moved = lambda a, b: ((a['x'] - b['x']) ** 2 + (a['y'] - b['y']) ** 2) ** 0.5

        async def push(pads, ms=800, x=0, y=-0.8):
            for name in pads:
                await js(f"{name}.stick('L', {x}, {y})")
            await wait(ms)
            for name in pads:
                await js(f"{name}.stick('L', 0, 0)")
            await wait(500)

        # two robots, spread out
        await pg.click('#btnConnect')
        await wait(2000)
        await pg.click('#btnConnect')
        await wait(2000)
        await js('__bots[0].x = -150; __bots[0].y = -150; __bots[1].x = 150; __bots[1].y = -150')

        # --- the robot parameter ---
        refused = await ev("spheroAgent.roll(0, 80, 500, 'b')")
        await pg.locator('#agentAllow').check()
        a0 = await bots()
        r1 = await ev("spheroAgent.roll(0, 80, 800, 'b')")
        a1 = await bots()
        r2 = await ev("spheroAgent.roll(90, 80, 800, 'Green')")
        a2 = await bots()
        check("roll(…, 'b') and roll(…, 'Green') drive robot B only, and stop it after ms (needs Allow)", 'error' in refused and r1.get('ok') and r2.get('ok')
              and moved(a0[1], a1[1]) > 15 and moved(a1[1], a2[1]) > 15 and moved(a0[0], a2[0]) < 1 and a2[1]['s'] == 0,
              f"B {moved(a0[1], a1[1]):.0f} + {moved(a1[1], a2[1]):.0f} cm, A {moved(a0[0], a2[0]):.0f} cm, speed after {a2[1]['s']}")
        a3 = await bots()
        await ev("spheroAgent.roll(180, 80, 800)")
        a4 = await bots()
        check('with no robot named, calls act on robot A as before', moved(a3[0], a4[0]) > 15 and moved(a3[1], a4[1]) < 1, f"A {moved(a3[0], a4[0]):.0f} cm")

        # --- both at once ---
        b0 = await bots()
        await js("window.__both = Promise.all([spheroAgent.roll(0, 80, 900, 'a'), spheroAgent.roll(0, 80, 900, 'b')]); 1")
        await wait(500)
        mid = await bots()
        await js('__both')
        b1 = await bots()
        check('Claude can drive both robots at the same time', mid[0]['s'] > 0 and mid[1]['s'] > 0 and moved(b0[0], b1[0]) > 15 and moved(b0[1], b1[1]) > 15,
              f"A {moved(b0[0], b1[0]):.0f} cm, B {moved(b0[1], b1[1]):.0f} cm")

        # --- spin, colour, tail light, set forward, status, sensors ---
        h0 = await js('__bots[1].h')
        await ev("spheroAgent.spin(90, 600, 'b')")
        await wait(300)
        h1 = await js('__bots[1].h')
        turned = ((h1 - h0 + 540) % 360) - 180
        col = await ev("spheroAgent.setColor('red', 'b')")
        clash = await ev("spheroAgent.setColor('red', 'a')")
        tail = await ev("spheroAgent.setTailLight(200, 'b')")
        await wait(200)
        leds = await js("__bots[1].leds.slice(-4).join(' | ')")
        off0 = await js('__bots[1].hOff')
        fwd = await ev("spheroAgent.setForward('b')")
        await wait(200)
        off1 = await js('__bots[1].hOff')
        st = await ev("spheroAgent.status('b')")
        st_a = await ev('spheroAgent.status()')
        sens = await ev("spheroAgent.getSensors('b')")
        check("spin, setColor, setTailLight, setForward, status and getSensors work on robot B (and colours stay exclusive)",
              50 < turned < 120 and col.get('colour') == '#ff0000' and 'too close' in clash.get('error', '') and tail.get('tailLight') == 200 and '0,1,200' in leds
              and fwd.get('ok') and off1 != off0 and st['robotId'] == 'b' and st['label'] == 'Green' and st['tailLight'] == 200 and st['position'] and st_a['robotId'] == 'a'
              and 'posX' in sens and st_a['otherRobots'][0]['id'] == 'b',
              f"turned {turned:.0f}°, colour {col}, A refused: {clash.get('error', '')[:30]}…, status B at {st['position']}")

        # --- interrupting Claude on B ---
        await js("window.__r = spheroAgent.roll(0, 80, 4000, 'b'); 1")
        await wait(500)
        pill = await js("document.getElementById('agentPill').textContent")
        moving = (await bots())[1]['s']
        await pg.click('#btnStop')
        r = await js('__r')
        await wait(200)
        after = (await bots())[1]['s']
        await js("selectDriveRobot('b')")
        await js("window.__r = spheroAgent.roll(0, 80, 4000, 'b'); 1")
        await wait(400)
        await pg.locator('body').click(position={'x': 5, 'y': 5})
        await pg.keyboard.down('KeyD')
        await wait(500)
        r_keys = await js('__r')
        await pg.keyboard.up('KeyD')
        await wait(400)
        await js("selectDriveRobot('a')")
        check("STOP, or driving robot B by hand, interrupts Claude on it (and the pill says Claude is driving)",
              'driving' in pill and moving > 0 and after == 0 and r.get('ok') is False and r_keys.get('ok') is False,
              f"STOP → {r}, keys → {r_keys.get('error')}")
        s0 = await bots()
        await js("window.__r = spheroAgent.roll(0, 80, 4000, 'b'); 1")
        await wait(400)
        one = await ev("spheroAgent.stop('b')")
        await wait(200)
        s1 = await bots()
        check("stop('b') stops just robot B", 'Green' in str(one) and s1[1]['s'] == 0, str(one))

        # --- what stays robot A's ---
        dt = await ev("spheroAgent.driveTo(0, 0, 60, 'b')")
        run = await ev("spheroAgent.run('log(1)', 'b')")
        bad = await ev("spheroAgent.roll(0, 50, 100, 'c')")
        rejects = await js("spheroAgent.driveTo(0, 0, 60, 'b').then(() => 'resolved', e => 'rejected')")   # an error is a rejected Promise, never a throw
        rs = await ev('spheroAgent.robots()')
        hlp = await js('spheroAgent.help()')
        check("the map, autopilot, camera and scripts say they are robot A's for now; an unknown robot is refused",
              'robot A for now' in dt.get('error', '') and 'robot A for now' in run.get('error', '') and 'No robot "c"' in bad.get('error', '')
              and 'claudeDriving' in rs[1] and "'b'" in hlp and rejects == 'rejected',
              dt.get('error', '')[:90])

        check('no errors in the page', not errors, '; '.join(errors[:3]))
        await browser.close()
    httpd.shutdown()
    ok = sum(1 for r in results if r)
    print(f'\n{ok}/{len(results)} checks passed')
    sys.exit(0 if ok == len(results) else 1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--headed', action='store_true')
    ap.add_argument('--chrome')
    asyncio.run(main(ap.parse_args()))
