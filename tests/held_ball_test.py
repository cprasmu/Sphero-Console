#!/usr/bin/env python3
"""Tests for the held-ball controller (backlog B41): hold one simulated Mini and tilt it to drive the other.
Also: the header lists both robots, and Sleep / Disconnect act on both.

    python3 tests/held_ball_test.py        # add --headed to watch, --chrome PATH to use an installed Chrome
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

        await js('__bots[0].x = -150; __bots[0].y = -150; __bots[1].x = 150; __bots[1].y = -150')
        head_txt = await js("document.getElementById('devname').textContent")
        check('the header lists both connected robots', 'SM-TEST ' in head_txt and 'SM-TEST2' in head_txt and 'Blue' in head_txt and 'Green' in head_txt, head_txt.strip())

        async def tilt(i, pitch=0, roll=0):
            await js(f'__bots[{i}].pitch = {pitch}; __bots[{i}].roll = {roll}')

        # --- hold Green ---
        await pg.locator('#ctlCard').scroll_into_view_if_needed()
        n = await js('__bots[1].leds.length')
        await pg.select_option('#heldPick', 'b')
        await wait(1000)
        hb = await ev('spheroAgent.heldBall()')
        leds = await js(f'__bots[1].leds.slice({n})')
        mask = await js('__mockMask')
        check('holding Green: its stabilisation goes off, its tail light comes on, it streams tilt fast, and it drives Blue', hb['on'] and hb['holding'] == 'b' and hb['drives'] == 'a' and hb['armed']
              and await js('__bots[1].stab') == 0 and '0,1,255' in leds and await js('robots[1].st.activeFields.map(f => f.key).join()') == 'pitch,roll,yaw,accX,accY,accZ',
              f"{hb['note']}")

        # --- tilt forward, right, level ---
        a0 = await bots()
        await tilt(1, pitch=-20)
        await wait(800)
        a1 = await bots()
        fwd = await js('state.lastSent')
        await tilt(1, roll=20)
        await wait(600)
        right = await js('state.lastSent')
        await tilt(1)
        await wait(500)
        level = await js('state.lastSent')
        a2 = await bots()
        check('tilting Green forward (its far side down, tail light toward you) drives Blue forward, tilting right turns it right, level stops it (Green never moves)', moved(a0[0], a1[0]) > 15 and fwd['speed'] > 50 and abs(fwd['heading']) < 5
              and 80 < right['heading'] < 100 and level['speed'] == 0 and moved(a0[1], a2[1]) < 1 and a2[1]['s'] == 0,
              f"forward {fwd}, right {right}, level {level}")

        # --- smoothing: a quick wobble across level doesn't swing the direction ---
        await tilt(1, pitch=-20, roll=3)
        await wait(600)
        h_before = (await js('state.lastSent'))['heading']
        await js('__bots[1].roll = -12')          # a quick wobble to the left, for one sample
        await wait(55)
        await js('__bots[1].roll = 3')
        await wait(120)
        sent = await js('state.lastSent')
        await tilt(1)
        await wait(500)
        check('smoothing: a one-sample wobble barely changes the direction', abs(((sent['heading'] - h_before + 540) % 360) - 180) < 20, f"{h_before}° → {sent['heading']}°")

        # --- nothing else can drive the ball in your hand ---
        await js("selectDriveRobot('b')")
        await pg.locator('body').click(position={'x': 5, 'y': 5})
        await pg.keyboard.down('KeyW')
        await wait(600)
        await pg.keyboard.up('KeyW')
        await pg.locator('#agentAllow').check()
        claude = await ev("spheroAgent.roll(0, 80, 500, 'b')")
        await js("selectDriveRobot('a')")
        b1 = await bots()
        check('the keys and Claude can\'t drive the ball you are holding', moved(a2[1], b1[1]) < 1 and 'being held' in claude.get('error', ''), claude.get('error', ''))

        # --- dropping it stops the runner until Set forward ---
        await tilt(1, pitch=-20)
        await wait(500)
        moving = (await js('state.lastSent'))['speed']
        await js('__bots[1].acc = [0, 0, 0.05]')          # free fall
        await wait(400)
        dropped = await ev('spheroAgent.heldBall()')
        stop1 = (await js('state.lastSent'))['speed']
        await js('__bots[1].acc = null')
        await wait(500)
        still = (await js('state.lastSent'))['speed']
        await pg.click('#heldFwd')                          # re-zero at the current tilt (20°): level again
        await wait(400)
        rezero = (await js('state.lastSent'))['speed']
        await tilt(1, pitch=-40)
        await wait(500)
        again = (await js('state.lastSent'))['speed']
        await tilt(1, pitch=-20)
        await wait(400)
        check('dropping the held ball stops Blue, and it stays stopped until Set forward (which re-zeroes the tilt)', moving > 50 and not dropped['armed'] and 'Dropped' in dropped['note'] and stop1 == 0
              and still == 0 and rezero == 0 and again > 50, f"{dropped['note']}; after Set forward: {rezero}, tilted more: {again}")

        # --- losing its signal stops the runner ---
        await tilt(1, pitch=-40)
        await wait(400)
        await js('robots[1].sphero.setSensorStreaming(0, 0, 0)')
        await wait(700)
        lost = await ev('spheroAgent.heldBall()')
        check("losing the held ball's signal stops Blue", not lost['armed'] and 'signal' in lost['note'] and (await js('state.lastSent'))['speed'] == 0, lost['note'])
        await tilt(1)

        # --- put it down: everything back ---
        await pg.select_option('#heldPick', 'off')
        await wait(800)
        back = await js("[__bots[1].stab, __bots[1].leds.slice(-3).join(' | '), robots[1].st.activeFields.length > 6]")
        check('choosing "Hold: nothing" gives Green its stabilisation, tail light and normal sensors back', back[0] == 1 and '0,1,0' in back[1] and back[2], str(back))

        # --- hold Blue (robot A) instead ---
        fields_a = await js('state.activeFields.length')
        await pg.select_option('#heldPick', 'a')
        await wait(1000)
        hb = await ev('spheroAgent.heldBall()')
        c0 = await bots()
        await tilt(0, pitch=-20)
        await wait(800)
        c1 = await bots()
        await tilt(0)
        await wait(400)
        script = await ev("spheroAgent.run('await roll(0, 80, 300)')")
        await pg.select_option('#heldPick', 'off')
        await wait(800)
        fields_a2 = await js('state.activeFields.length')
        check('holding Blue drives Green; Blue can\'t be driven meanwhile; afterwards Blue streams its usual sensors again', hb['holding'] == 'a' and hb['drives'] == 'b' and moved(c0[1], c1[1]) > 15 and moved(c0[0], c1[0]) < 1
              and 'being held' in str(script) and fields_a2 == fields_a and await js('__bots[0].stab') == 1, f"Green moved {moved(c0[1], c1[1]):.0f} cm; script: {str(script)[:60]}")

        # --- a Mini that refuses "stabilisation off" (seen on a real one): the rest still happens ---
        await js('__bots[1].noStab = true; __bots[1].raw = null')
        n = await js('__bots[1].leds.length')
        await pg.select_option('#heldPick', 'b')
        await wait(1000)
        hb = await ev('spheroAgent.heldBall()')
        leds = await js(f'__bots[1].leds.slice({n})')
        raw_log = await js('JSON.stringify(__bots[1].rawLog || [])')
        fields = await js("robots[1].st.activeFields.map(f => f.key).join()")
        await pg.select_option('#heldPick', 'off')
        await wait(800)
        check('a Mini that refuses "stabilisation off" still gets its tail light, fast tilt stream and motors off (raw stop)', hb['armed'] and '0,1,255' in leds and '[0,0]' in raw_log and fields == 'pitch,roll,yaw,accX,accY,accZ',
              f"raw {raw_log[-20:]}, fields {fields}")
        await js('__bots[1].noStab = false')

        # --- Sleep and Disconnect act on both ---
        await pg.click('#btnSleep')
        await wait(900)
        slept = await js('[__bots[0].slept, __bots[1].slept, robots[0].sphero.connected, robots[1].sphero.connected]')
        check('Sleep puts both robots to sleep', slept == [True, True, False, False], str(slept))
        await js("window.__pick = 0"); await pg.click('#btnReconnect') if await pg.locator('#btnReconnect').is_visible() else None
        await wait(1500)
        await (pg.locator('[data-robot="b"] .rbRecon')).click()
        await wait(1500)
        both = await js('[robots[0].sphero.connected, robots[1].sphero.connected]')
        await pg.click('#btnDisconnect')
        await wait(500)
        gone = await js('[robots[0].sphero.connected, robots[1].sphero.connected]')
        check('Disconnect disconnects both robots', both == [True, True] and gone == [False, False], f"before {both}, after {gone}")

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
