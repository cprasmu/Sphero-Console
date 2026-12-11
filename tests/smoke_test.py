#!/usr/bin/env python3
"""End-to-end smoke test of Sphero Console, with a simulated Sphero Mini and a simulated webcam.

No robot or camera needed: tests/mock_bluetooth.js replaces navigator.bluetooth with a fake
Sphero Mini (with simple physics), and tests/mock_camera.js replaces the webcam with a canvas
that draws that fake ball on a floor seen in perspective.

    pip install playwright && python3 -m playwright install chromium
    python3 tests/smoke_test.py                 # run the checks
    python3 tests/smoke_test.py --screenshots   # also refresh the pictures in docs/images
    python3 tests/smoke_test.py --headed        # watch it
    python3 tests/smoke_test.py --chrome /path/to/chrome   # use an installed Chrome instead
"""
import argparse, asyncio, functools, http.server, json, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TESTS, IMAGES = ROOT / 'tests', ROOT / 'docs' / 'images'
results = []


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def check(name, ok, detail=''):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"   ({detail})" if detail not in ('', None) else ''), flush=True)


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
        await pg.add_init_script('window.__walls = [-400, 400, -300, 400]')   # room walls well outside the camera picture
        await pg.add_init_script(path=str(TESTS / 'mock_bluetooth.js'))
        await pg.add_init_script(path=str(TESTS / 'mock_camera.js'))
        await pg.goto(url)
        await pg.evaluate('localStorage.clear()')
        await pg.reload()

        async def ev(js):
            """Evaluate a promise-returning expression in the page and return its JSON value."""
            r = await pg.evaluate(f"(async () => {{ try {{ return JSON.stringify(await {js}); }} catch (e) {{ return JSON.stringify({{ error: e.message }}); }} }})()")
            return json.loads(r)

        async def shot(name, locator=None, pad=None):
            if not args.screenshots:
                return
            IMAGES.mkdir(parents=True, exist_ok=True)
            extra = {'quality': 84} if name.endswith('.jpg') else {}
            if locator:
                box = await pg.locator(locator).bounding_box()
                t, b = pad or (50, 120)
                await pg.screenshot(path=str(IMAGES / name), clip={'x': box['x'] - 14, 'y': box['y'] - t, 'width': box['width'] + 28, 'height': box['height'] + t + b}, **extra)
            else:
                await pg.screenshot(path=str(IMAGES / name), **extra)

        # --- connecting and basic control -------------------------------------------------
        await pg.click('#btnConnect')
        await pg.wait_for_timeout(2000)
        st = await ev('spheroAgent.status()')
        check('connects to the (simulated) robot', st.get('connected') is True, st.get('robot'))
        check('reads the battery voltage', bool(st.get('batteryVolts')), f"{st.get('batteryVolts')} V")
        r = await ev('spheroAgent.roll(0, 60, 300)')
        check('Claude control stays off until "Allow Claude to control" is ticked', 'error' in r)
        await pg.click('#agentPill')
        await pg.evaluate('__bot.x = -45; __bot.y = -15; __bot.v = 0')
        await pg.wait_for_timeout(600)
        r = await ev('spheroAgent.driveShape("square", 30, 70)')
        check('autopilot drives a 30 cm square', r.get('ok') is True, r.get('error'))
        await shot('console.png')

        # --- camera ---------------------------------------------------------------------------
        await pg.evaluate('__bot.x = -45; __bot.y = -15; __bot.v = 0')
        await pg.wait_for_timeout(800)
        await pg.click('#btnCamOn')
        await pg.wait_for_timeout(1200)
        r = await ev('spheroAgent.calibrateCamera(40)')
        check('camera calibration fits the floor', r.get('ok') is True and r.get('rmsCm', 99) < 1, f"rms {r.get('rmsCm')} cm, {r.get('points')} spots")
        r = await ev('spheroAgent.autoAim()')
        check('auto-aim lines up forward with the picture', r.get('ok') is True, r.get('error') or f"turned {r.get('turnedDeg')}°")
        await pg.evaluate('window.__toy = { x: -10, y: 25 }')   # a green card on the floor
        await pg.wait_for_timeout(400)

        # --- driving by sight --------------------------------------------------------------------
        look = await ev('spheroAgent.look(60)')
        green = [o for o in look.get('objects', []) if o['colour'] == 'green']
        check('"What Claude sees" finds the green card', bool(green), green and f"at {green[0]['x']}, {green[0]['y']}")
        await pg.wait_for_timeout(300)
        await shot('claude-view.jpg')
        b = look['ball']
        r = await ev(f"spheroAgent.goTo({b['x'] + 15}, {b['y'] + 15})")
        check('goTo arrives where it was sent', r.get('arrived') is True, f"missed by {r.get('missCm')} cm")
        r = await ev(f"spheroAgent.goTo({b['x'] + 300}, {b['y']})")
        check('keep-in-view stops it at the edge of the picture', 'edge of the camera picture' in str(r.get('error', '')), r.get('error') or r)
        await ev('spheroAgent.lookClose()')

        # --- camera games: coins -------------------------------------------------------------------
        await pg.click('.tab[data-tab="camgames"]')
        await pg.select_option('#cgGame', 'coins')
        await pg.locator('#cgView').scroll_into_view_if_needed()
        await pg.click('#cgStart')
        await pg.wait_for_timeout(500)
        n = await pg.evaluate('cg.coins.list.length')
        check('coin collector puts coins on the floor', n == 3, f'{n} coins')
        await pg.evaluate('cg.coins.tEnd = performance.now()')
        await pg.wait_for_timeout(300)

        # --- camera games: curling -------------------------------------------------------------------
        await pg.evaluate('__bot.x = -45; __bot.y = -15; __bot.v = 0')
        await pg.wait_for_timeout(1500)
        await pg.select_option('#cgGame', 'curl')
        await pg.evaluate("window.__toy = null; cg.curl.target = { x: cgBall().x, y: cgBall().y + 90 }; store.set('cg.curlTarget', cg.curl.target)")
        await pg.click('#cgStart')
        for _ in range(60):
            await pg.wait_for_timeout(250)
            if await pg.evaluate('cg.curl.phase') == 'aim':
                break
        check('curling checks the heading, then waits for the first throw', await pg.evaluate('cg.curl.phase') == 'aim')
        for i in range(4):
            c = await ev('spheroAgent.curling()')
            if c['turn'] == 'Claude':
                r = await ev(f"spheroAgent.curlThrow({c['bearingToTarget'] + (3, -2, 1, -3)[i]}, {(82, 90, 86, 94)[i]})")
            else:
                r = json.loads(await pg.evaluate(f"curlThrow(cg.curl.turn, {c['bearingToTarget'] + (3, -2, 1, -3)[i]}, {(82, 90, 86, 94)[i]}).then(JSON.stringify)"))
            if not r.get('ok'):
                break
            for _ in range(60):
                await pg.wait_for_timeout(250)
                if await pg.evaluate('cg.curl.phase') in ('aim', 'over'):
                    break
        c = await ev('spheroAgent.curling()')
        stones = [s['distanceCm'] for s in c['stones']]
        check('a curling end is played and scored', c['phase'] == 'over' and len(stones) == 4 and sum(c['score'].values()) >= 1,
              f"stones {stones} cm, score {c['score']}")
        await shot('game-curling.jpg', '#cgView')

        check('no errors in the page', not errors, '; '.join(errors[:3]))
        await browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return all(results)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--screenshots', action='store_true', help='refresh the pictures in docs/images')
    ap.add_argument('--headed', action='store_true', help='show the browser')
    ap.add_argument('--chrome', help='path to a Chrome/Chromium to use instead of Playwright\'s')
    sys.exit(0 if asyncio.run(main(ap.parse_args())) else 1)
