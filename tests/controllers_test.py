#!/usr/bin/env python3
"""Tests for the input layer and the Controllers card (backlog B48): two simulated robots and two simulated controllers.

    python3 tests/controllers_test.py        # add --headed to watch, --chrome PATH to use an installed Chrome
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
        await pg.locator('#ctlCard').scroll_into_view_if_needed()

        # --- the card ---
        srcs = await js("[...document.querySelectorAll('#ctlList .ctlrow')].map(r => r.dataset.src)")
        await js('__pad.connect()')
        await wait(400)
        await js("__pad.stick('L', 0.7, -0.7); __pad.set('A', 1)")
        await wait(300)
        srcs2 = await js("[...document.querySelectorAll('#ctlList .ctlrow')].map(r => r.dataset.src)")
        ink = await js("""(() => { const c = document.querySelector('[data-src="gp0"] .ctlLive'); if (!c) return 0;
            const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; })()""")
        await js("__pad.reset()")
        await wait(300)
        check('the Controllers card lists the held ball, keyboard, on-screen pad and tilt, and a controller with a live view', srcs == ['held', 'keys', 'touch', 'tilt'] and srcs2 == ['gp0', 'held', 'keys', 'touch', 'tilt'] and ink > 200,
              f"{srcs2}, live view {ink} px")

        # --- one controller follows Drive this; Tab moves it ---
        a0 = await bots()
        await push(['__pad'])
        a1 = await bots()
        await pg.locator('body').click(position={'x': 5, 'y': 5})
        await pg.keyboard.press('Tab')
        await wait(300)
        await push(['__pad'])
        a2 = await bots()
        check('one controller follows Drive this (Tab moves it to the other robot)', moved(a0[0], a1[0]) > 15 and moved(a0[1], a1[1]) < 1 and moved(a1[1], a2[1]) > 15 and moved(a1[0], a2[0]) < 1,
              f"A {moved(a0[0], a1[0]):.0f} cm, then B {moved(a1[1], a2[1]):.0f} cm")

        # --- two controllers pair up and drive at the same time ---
        await js('__pad2.connect()')
        await wait(500)
        binds = await ev('spheroAgent.controller()')
        b0 = await bots()
        await js("__pad.stick('L', 0, -0.8); __pad2.stick('L', 0, -0.8)")
        await wait(400)
        live_a = await js("document.querySelector('[data-robot=\"a\"] .rbLive').textContent")
        await wait(400)
        await js("__pad.stick('L', 0, 0); __pad2.stick('L', 0, 0)")
        await wait(500)
        b1 = await bots()
        drives = [c['drives'] for c in binds['controllers']]
        check('two controllers and two robots pair up: controller 1 drives A, controller 2 drives B, both at once', drives == ['a', 'b'] and moved(b0[0], b1[0]) > 15 and moved(b0[1], b1[1]) > 15 and 'controller 1' in live_a,
              f"drives {drives}, A {moved(b0[0], b1[0]):.0f} cm, B {moved(b0[1], b1[1]):.0f} cm, '{live_a.split(' · ')[-1]}'")
        c1 = await bots()
        await push(['__pad2'])
        c2 = await bots()
        check('each controller only moves its own robot', moved(c1[1], c2[1]) > 15 and moved(c1[0], c2[0]) < 1, f"B {moved(c1[1], c2[1]):.0f} cm, A {moved(c1[0], c2[0]):.0f} cm")

        # --- each controller has its own mode ---
        await js("padSetMode('racing', ctl.pads.get(1))")
        d0 = await bots()
        await js("__pad2.set('RT', 1)")
        await wait(700)
        await js("__pad2.set('RT', 0)")
        await wait(500)
        d1 = await bots()
        modes = [c['mode'] for c in (await ev('spheroAgent.controller()'))['controllers']]
        ui_mode = await js("document.querySelector('[data-src=\"gp1\"] .ctlMode').value")
        await js("padSetMode('arcade', ctl.pads.get(1))")
        check('each controller has its own driving mode (controller 2 racing, controller 1 arcade)', modes == ['arcade', 'racing'] and ui_mode == 'racing' and moved(d0[1], d1[1]) > 15 and moved(d0[0], d1[0]) < 1,
              f"modes {modes}, RT moved B {moved(d0[1], d1[1]):.0f} cm")

        # --- rumble goes to the right controller ---
        await js('__pad.pad.effects = []; __pad2.pad.effects = []')
        await pg.locator('[data-src="gp1"] .ctlRumble').click()
        await wait(200)
        test = await js('[__pad.pad.effects.length, __pad2.pad.effects.length]')
        await wait(500)
        await js('__pad.pad.effects = []; __pad2.pad.effects = []')
        await js("padRumble('bump', robots[1])")
        bump_b = await js('[__pad.pad.effects.length, __pad2.pad.effects.length]')
        await wait(300)
        await js('__pad.pad.effects = []; __pad2.pad.effects = []')
        await js('onCollision(new Uint8Array(16))')
        bump_a = await js('[__pad.pad.effects.length, __pad2.pad.effects.length]')
        check('Rumble test buzzes only that controller, and a bump buzzes only the controller driving that robot', test == [0, 1] and bump_b == [0, 1] and bump_a == [1, 0],
              f"test {test}, B's bump {bump_b}, A's bump {bump_a}")

        # --- choosing in the card ---
        await js("__pad2.stick('L', 0, -0.8)")
        await wait(500)
        await pg.locator('[data-src="gp1"] .ctlBind').select_option('off')
        await wait(400)
        stopped = (await bots())[1]['s']
        e0 = await bots()
        await wait(600)
        e1 = await bots()
        await js("__pad2.stick('L', 0, 0)")
        await pg.locator('[data-src="keys"] .ctlBind').select_option('b')
        await js("selectDriveRobot('a')")
        await wait(300)
        f0 = await bots()
        await pg.locator('body').click(position={'x': 5, 'y': 5})
        await pg.keyboard.down('KeyW')
        await wait(700)
        await pg.keyboard.up('KeyW')
        await wait(500)
        f1 = await bots()
        saved = await js("JSON.parse(localStorage.getItem('sphero.inputs.bind') || '{}')")
        check('choosing in the card: controller 2 set to "Nothing" stops B and stops driving it; the keys set to Green drive B while A is picked', stopped == 0 and moved(e0[1], e1[1]) < 2 and moved(f0[1], f1[1]) > 15 and moved(f0[0], f1[0]) < 1 and saved.get('gp1') == 'off' and saved.get('keys') == 'b',
              f"B speed {stopped} after Off, keys moved B {moved(f0[1], f1[1]):.0f} cm, saved {saved}")

        # --- a dropped controller stops only its robot ---
        await pg.locator('[data-src="gp1"] .ctlBind').select_option('b')
        await pg.locator('[data-src="keys"] .ctlBind').select_option('auto')
        await wait(200)
        await js("__pad.stick('L', 0, -0.8); __pad2.stick('L', 0, -0.8)")
        await wait(500)
        await js('__pad2.disconnect()')
        await wait(300)
        g0 = await bots()
        await wait(500)
        g1 = await bots()
        await js("__pad.stick('L', 0, 0)")
        await wait(400)
        rows = await js("[...document.querySelectorAll('#ctlList .ctlrow[data-src]')].map(r => r.dataset.src)")
        check('a dropped controller stops only its own robot (the other keeps going)', g0[1]['s'] == 0 and moved(g0[1], g1[1]) < 2 and moved(g0[0], g1[0]) > 5 and 'gp1' not in rows,
              f"B speed {g0[1]['s']}, A moved {moved(g0[0], g1[0]):.0f} cm, rows {rows}")

        # --- Claude can see and choose bindings, only when allowed ---
        refused = await ev("spheroAgent.bindInput('keys', 'b')")
        await pg.locator('#agentAllow').check()
        ok = await ev("spheroAgent.bindInput('keys', 'b')")
        st = await ev('spheroAgent.controller()')
        await ev("spheroAgent.bindInput('keys', 'auto')")
        await pg.locator('#agentAllow').uncheck()
        check("Claude can read the controllers and choose what an input drives (only with Allow ticked)", 'error' in refused and ok.get('drives') == 'b' and st['inputs']['keys'] == 'b' and len(st['controllers']) == 1,
              f"refused: {refused.get('error', '')[:40]}…, then {ok}")

        # --- STOP still stops everything, whatever drives what ---
        await js("__pad.stick('L', 0, -0.8)")
        await wait(400)
        await pg.click('#btnStop')
        await wait(300)
        h = await bots()
        await wait(600)
        h2 = await bots()
        await js("__pad.stick('L', 0, 0)")
        await wait(300)
        await push(['__pad'])
        h3 = await bots()
        check('STOP stops every robot, and a stick still held doesn\'t restart it (let go, then it drives again)', h[0]['s'] == 0 and h[1]['s'] == 0 and moved(h[0], h2[0]) < 3 and moved(h2[0], h3[0]) > 15,
              f"speeds {h[0]['s']}, {h[1]['s']}; held stick moved A {moved(h[0], h2[0]):.0f} cm; after letting go {moved(h2[0], h3[0]):.0f} cm")

        # --- a gamepad without the standard layout (a SpaceMouse receiver) is listed but never drives ---
        await js("""(() => { const orig = navigator.getGamepads; const sm = { id: '3Dconnexion Universal Receiver (Vendor: 256f Product: c652)', index: 2, connected: true, mapping: '',
            axes: [0, -0.9, 0, 0, 0, 0], buttons: [{ pressed: false, value: 0 }, { pressed: false, value: 0 }], timestamp: 1 };
            navigator.getGamepads = () => { const l = orig(); l[2] = sm; return l; }; })()""")
        i0 = await bots()
        await wait(800)
        i1 = await bots()
        st = await ev('spheroAgent.controller()')
        card = await js("document.getElementById('ctlList').textContent")
        check('a non-standard gamepad (a SpaceMouse receiver) is listed as ignored and never drives', len(st['controllers']) == 1 and 'not an Xbox-style controller' in card and 'SpaceMouse' in card
              and moved(i0[0], i1[0]) < 1 and moved(i0[1], i1[1]) < 1, f"{len(st['controllers'])} controller(s)")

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
