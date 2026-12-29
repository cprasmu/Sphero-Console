#!/usr/bin/env python3
"""Tests for the Xbox controller features that use the camera (backlog B10 camera director, B11 curling),
with a simulated robot, webcam and controller.

    python3 tests/gamepad_camera_test.py     # add --headed to watch, --chrome PATH to use an installed Chrome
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
        for f in ('mock_bluetooth.js', 'mock_camera.js', 'mock_gamepad.js'):
            await pg.add_init_script(path=str(TESTS / f))
        await pg.goto(url)
        await pg.evaluate('localStorage.clear()')
        await pg.reload()
        js, wait = pg.evaluate, pg.wait_for_timeout

        async def ev(expr):
            return json.loads(await js(f"(async () => {{ try {{ return JSON.stringify(await {expr}); }} catch (e) {{ return JSON.stringify({{ error: e.message }}); }} }})()"))

        await pg.click('#btnConnect')
        await wait(2000)
        await pg.click('#agentPill')
        await js('__bot.x = -45; __bot.y = -15; __bot.v = 0')
        await wait(600)
        await pg.click('#btnCamOn')
        await wait(1200)
        r = await ev('spheroAgent.calibrateCamera(40)')
        await ev('spheroAgent.autoAim()')
        check('setup: camera calibrated', r.get('ok') is True, f"rms {r.get('rmsCm')} cm")
        await js('__pad.connect()')
        await wait(300)

        # ---------------- B10 camera director ----------------
        await pg.locator('#camView').scroll_into_view_if_needed()
        await wait(300)
        v0 = await js('({ ...cam.view })')
        await js("__pad.tap('L3')")
        await wait(200)
        on = (await ev('spheroAgent.controller()'))['director']['on']
        speed0 = await js("$('#maxSpeed').value")
        await js("__pad.tap('UP')")
        await js("__pad.tap('UP')")
        await wait(200)
        v1 = await js('({ ...cam.view })')
        d = (await ev('spheroAgent.controller()'))['director']
        check('B10 left-stick click turns the camera director on; D-pad ▲ zooms the camera view (not the speed)',
              on and abs(d['zoom'] - 1.5625) < 0.01 and abs(v1['sc'] / v0['sc'] - 1.5625) < 0.02 and await js("$('#maxSpeed').value") == speed0,
              f"zoom ×{d['zoom']}, scale {v0['sc']:.3f} → {v1['sc']:.3f}")
        h0 = await js('(__bot.hOff || 0)')
        cmd_h0 = await js('__bot.cmdH')
        await js("__pad.stick('R', 1, 0)")
        await wait(500)
        await js("__pad.stick('R', 0, 0)")
        await wait(150)
        d = (await ev('spheroAgent.controller()'))['director']
        bot_h = await js('__bot.cmdH')
        check('B10 the right stick pans the view (and does not turn the ball)', d['pan'][0] > 80 and bot_h == cmd_h0, f"pan {d['pan']}")
        # the same zoom and pan apply to the camera games view and to What Claude sees
        await pg.click('.tab[data-tab="camgames"]')
        await pg.select_option('#cgGame', 'coins')
        await js("document.getElementById('cgZoom').checked = false")
        await wait(400)
        g = await js('({ ...cg.view })')
        await ev('spheroAgent.look(30)')
        await wait(400)
        sv = await js('({ ...sight.view })')
        await ev('spheroAgent.lookClose()')
        fit_cg = await js("(() => { const c = $('#cgView').getBoundingClientRect(); return Math.min(c.width / cam.video.videoWidth, c.height / cam.video.videoHeight); })()")
        check('B10 the director zooms the camera games view and What Claude sees too', abs(g['sc'] / fit_cg - 1.5625) < 0.03 and sv['sc'] > 0,
              f"games view ×{g['sc'] / fit_cg:.2f}")
        await js("__pad.tap('R3')")
        await wait(200)
        d = (await ev('spheroAgent.controller()'))['director']
        reset_ok = d['zoom'] == 1 and d['pan'] == [0, 0] and await js('(__bot.hOff || 0)') == h0
        await js("__pad.tap('L3')")
        await wait(200)
        off = not (await ev('spheroAgent.controller()'))['director']['on']
        check('B10 right-stick click resets the view (not the heading); left-stick click turns it off', reset_ok and off)

        # ---------------- B11 curling with the controller ----------------
        await js('__bot.x = -45; __bot.y = -15; __bot.v = 0')
        await wait(1500)
        await pg.select_option('#cgGame', 'curl')
        await js("cg.curl.target = { x: cgBall().x, y: cgBall().y + 90 }; store.set('cg.curlTarget', cg.curl.target)")
        await js("__pad.tap('A')")     # A starts the game
        for _ in range(60):
            await wait(250)
            if await js('cg.curl.phase') == 'aim':
                break
        c = await ev('spheroAgent.curling()')
        aim0 = (await ev('spheroAgent.controller()'))['curlingAim']
        check('B11 A starts curling; on your turn the controller aims at the target by default',
              c['phase'] == 'aim' and c['turn'] == 'You' and aim0 and abs(((aim0['heading'] - c['bearingToTarget'] + 540) % 360) - 180) < 4,
              f"aim {aim0 and aim0['heading']}°, bearing {c['bearingToTarget']}°")
        await js("__pad.stick('R', 0.5, 0)")
        await wait(400)
        await js("__pad.stick('R', 0, 0)")
        await wait(100)
        aim1 = (await ev('spheroAgent.controller()'))['curlingAim']['heading']
        turned = ((aim1 - aim0['heading'] + 540) % 360) - 180
        ball_h = await js('__bot.cmdH')
        n0 = await js('__pad.pad.effects.length')
        await js("__pad.set('A', 1)")
        await wait(700)
        mid = (await ev('spheroAgent.controller()'))['curlingAim']['power']
        await js("__pad.set('A', 0)")
        await wait(200)
        n1 = await js('__pad.pad.effects.length')
        ramp = await js(f'__pad.pad.effects.slice({n0}).map(e => e.strongMagnitude)')
        check('B11 the right stick turns the aim (not the ball); holding A charges the power with a building rumble',
              5 < turned < 15 and 100 < mid < 170 and n1 - n0 >= 4 and ramp[-1] > ramp[0],
              f"aim turned {turned:.0f}°, power {mid}, {n1 - n0} rumbles {ramp[0]:.2f}→{ramp[-1]:.2f}")
        for _ in range(80):
            await wait(250)
            if await js('cg.curl.phase') in ('aim', 'over') and await js('cg.curl.stones.length') == 1:
                break
        c = await ev('spheroAgent.curling()')
        h = c['history'][0] if c['history'] else {}
        check('B11 letting go of A throws with that aim and power', h.get('who') == 'You' and abs(((h.get('heading', 0) - aim1 + 540) % 360) - 180) < 3 and 100 < h.get('power', 0) < 180,
              f"thrown at {h.get('heading')}° power {h.get('power')}, stone {c['stones'][0]['distanceCm'] if c['stones'] else '-'} cm")
        # Claude's turn: A must not throw or stop the game
        await js("__pad.tap('A')")
        await wait(300)
        c2 = await ev('spheroAgent.curling()')
        check("B11 on Claude's turn A does nothing (no throw, the game keeps running)", c2['running'] and c2['turn'] == 'Claude' and len(c2['stones']) == 1)
        await pg.locator('#cgView').scroll_into_view_if_needed()
        r = await ev(f"spheroAgent.curlThrow({c2['bearingToTarget']}, 88)")
        for _ in range(60):
            await wait(250)
            if await js('cg.curl.phase') == 'aim':
                break
        await js("__pad.stick('R', 0, 0)")
        await wait(300)
        if args.screenshot:
            await js("__pad.set('A', 1)")
            await wait(900)
            await pg.screenshot(path=args.screenshot, clip=await pg.locator('#cgView').bounding_box())
            await js("__pad.set('A', 0)")
            await wait(4000)

        check('no errors in the page', not errors, '; '.join(errors[:3]))
        await browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return all(results)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--headed', action='store_true')
    ap.add_argument('--chrome')
    ap.add_argument('--screenshot', help='save a picture of the curling view while charging')
    sys.exit(0 if asyncio.run(main(ap.parse_args())) else 1)
