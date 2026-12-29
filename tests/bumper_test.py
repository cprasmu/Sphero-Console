#!/usr/bin/env python3
"""Tests for bumper cars (backlog B14): two simulated robots that can bump into each other.

    python3 tests/bumper_test.py        # add --headed to watch, --chrome PATH to use an installed Chrome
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

        async def place(ax, ay, bx, by):
            await js(f'__bots[0].x = {ax}; __bots[0].y = {ay}; __bots[1].x = {bx}; __bots[1].y = {by}')
            await wait(200)

        async def hearts():
            return await js("[...document.querySelectorAll('#bcBoard .bcPlayer')].map(p => p.querySelectorAll('.bcHearts span:not(.muted)').length)")

        async def ram(key='KeyW', ms=1200):
            await pg.locator('body').click(position={'x': 5, 'y': 5})
            await pg.keyboard.down(key)
            await wait(ms)
            await pg.keyboard.up(key)
            await wait(500)

        await pg.click('[data-tab="bumper"]')
        await wait(300)
        board = await js("document.getElementById('bcBoard').textContent")
        h0 = await hearts()
        check('the Bumper cars tab shows both robots with their lives and what drives them', 'Blue' in board and 'Green' in board and h0 == [3, 3] and 'driven by keys' in board, f"hearts {h0}")

        # --- countdown: bumps don't count yet ---
        await place(0, -40, 0, 0)
        await pg.click('#bcStart')
        await wait(300)
        await ram(ms=900)
        during = await ev('spheroAgent.bumperCars()')
        check('nothing counts during the 3-2-1 countdown', during['running'] and during['countdown'] and [p['lives'] for p in during['players']] == [3, 3], str([p['lives'] for p in during['players']]))
        await wait(2200)

        # --- a ram: Blue drives into a standing Green ---
        await place(0, -50, 0, 0)
        n = await js('__bots[1].leds.length')
        await ram()
        st = await ev('spheroAgent.bumperCars()')
        leds_b = await js(f'__bots[1].leds.slice({n})')
        check('Blue rams a standing Green: Green loses a life and blinks white', [p['lives'] for p in st['players']] == [3, 2] and any('rammed Green' in h for h in st['hits'])
              and '0,14,255,255,255' in leds_b and await hearts() == [3, 2], st['hits'][0] if st['hits'] else 'no hits')

        # --- a wall (one ball feels it) doesn't count ---
        await wait(1600)
        await js('__collide(0, 120)')
        await wait(400)
        st2 = await ev('spheroAgent.bumperCars()')
        check('a bump only one ball feels (a wall) costs nothing', [p['lives'] for p in st2['players']] == [3, 2], str([p['lives'] for p in st2['players']]))

        # --- head-on at the same speed: both lose a life ---
        await place(0, -60, 0, 0)
        await js("__bots[1].h = 180; __bots[1].hOff = 180")   # Green faces Blue
        await pg.locator('#agentAllow').check()
        await js("Promise.all([spheroAgent.roll(0, 80, 1500, 'a'), spheroAgent.roll(0, 80, 1500, 'b')]); 1")
        await wait(1900)
        st3 = await ev('spheroAgent.bumperCars()')
        check('head-on at the same speed: both lose a life', [p['lives'] for p in st3['players']] == [2, 1] and 'Head-on' in st3['hits'][0], st3['hits'][0])

        # --- the last life: Green rams Blue? no, Blue finishes Green: Blue wins ---
        await wait(1600)
        await js("__bots[1].h = 0; __bots[1].hOff = 0")
        await place(0, -50, 0, 0)
        await ram()
        st4 = await ev('spheroAgent.bumperCars()')
        board = await js("document.getElementById('bcBoard').textContent")
        start_label = await js("document.getElementById('bcStart').textContent")
        check('the last life lost ends the game: Blue wins (and the win is counted)', not st4['running'] and st4['winner'] == 'a' and 'Blue wins' in st4['hits'][0] and '1 win' in board and start_label == 'Start bumper cars',
              st4['hits'][0])
        await wait(4000)
        last_b = await js('__bots[1].leds.slice(-1)[0]')
        check('after the game both lights go back to their own colours', last_b == '0,14,0,255,0' and await hearts() == [3, 3], last_b)

        # --- the one-controller set-up button ---
        await js('__pad.connect()')
        await wait(400)
        await pg.click('#bcControls')
        await wait(300)
        c = await ev('spheroAgent.controller()')
        check('"Keys → 1st robot, controller → 2nd" binds them that way', c['inputs']['keys'] == 'a' and c['controllers'][0]['drives'] == 'b', f"{c['inputs']}, controller drives {c['controllers'][0]['drives']}")

        # --- A on the controller doesn't stop a running game ---
        await js("selectDriveRobot('a')")
        await pg.click('#bcStart')
        await wait(300)
        await js("__pad.tap('A')")
        await wait(300)
        still = (await ev('spheroAgent.bumperCars()'))['running']
        await pg.click('#bcStart')
        check("the controller's A doesn't stop a running game; Stop game does", still and not (await ev('spheroAgent.bumperCars()'))['running'])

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
