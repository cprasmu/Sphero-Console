#!/usr/bin/env python3
"""Tests for the Xbox controller features (backlog B01-B09), with a simulated robot and a simulated controller.

    python3 tests/gamepad_test.py            # add --headed to watch, --chrome PATH to use an installed Chrome
"""
import argparse, asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke_test import serve, check, results, ROOT, TESTS   # same server and PASS/FAIL reporting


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
        await pg.add_init_script(path=str(TESTS / 'mock_bluetooth.js'))
        await pg.add_init_script(path=str(TESTS / 'mock_gamepad.js'))
        await pg.goto(url)
        await pg.evaluate('localStorage.clear()')
        await pg.reload()
        js = pg.evaluate
        wait = pg.wait_for_timeout

        async def ev(expr):
            return json.loads(await js(f"(async () => {{ try {{ return JSON.stringify(await {expr}); }} catch (e) {{ return JSON.stringify({{ error: e.message }}); }} }})()"))

        async def bot():
            return await js('({ x: __bot.x, y: __bot.y, s: __bot.cmdS, h: __bot.cmdH, raw: __bot.raw, sent: state.lastSent, mode: state.mode })')

        async def idle(ms=500):
            await js('__pad.reset()')
            await wait(ms)

        await pg.click('#btnConnect')
        await wait(2000)
        await js('__bot.x = -40; __bot.y = -20; __bot.v = 0')
        await js('__pad.connect()')
        await wait(300)
        c = await ev('spheroAgent.controller()')
        check('controller is detected and shown', c.get('connected') and await pg.is_visible('#padRow'), c.get('name'))

        # B01 precision
        await js("__pad.stick('L', 0, -1)")
        await wait(500)
        full = (await bot())['sent']['speed']
        await js("__pad.set('LB', 1)")
        await wait(400)
        slow = (await bot())['sent']['speed']
        await js("__pad.set('LB', 0)")
        check('B01 LB precision cuts the speed (never below the rolling minimum)', full >= 135 and slow < full and slow <= 75, f'{full} → {slow}')

        # B02 buttons: B stops (and holds), D-pad speed, X colour, A confirm, Menu help
        await js("__pad.set('B', 1)")
        await wait(300)
        b = await bot()
        await js("__pad.set('B', 0)")
        await idle()
        check('B02 B stops the ball, even with the stick still pushed', b['s'] == 0 and b['sent']['speed'] == 0)
        await js("__pad.tap('UP')")
        await wait(250)
        up = int(await js("$('#maxSpeed').value"))
        await js("__pad.tap('DOWN')")
        await wait(250)
        down = int(await js("$('#maxSpeed').value"))
        check('B02 D-pad up/down changes the max speed', (up, down) == (150, 140), f'{up}, {down}')
        c0 = await js("$('#ledColor').value")
        await js("__pad.tap('X')")
        await wait(250)
        c1 = await js("$('#ledColor').value")
        check('B02 X changes the light colour', c0 != c1, f'{c0} → {c1}')
        await pg.click('.tab[data-tab="macro"]')
        await js("__pad.tap('A')")
        await wait(300)
        check('B02 A presses the open tab\'s main button', 'Nothing to play' in await pg.inner_text('#macroStatus'))
        await js("__pad.tap('MENU')")
        await wait(200)
        shown = await pg.is_visible('#padHelp')
        await js("__pad.tap('MENU')")
        await wait(200)
        check('B02 Menu shows and hides the controller help', shown and not await pg.is_visible('#padHelp'))

        # B03 rumble
        n0 = await js('__pad.pad.effects.length')
        await js('onCollision(new Uint8Array(16))')
        await wait(100)
        fx = await js('__pad.pad.effects.slice(-1)[0]')
        await js("document.getElementById('padRumble').click()")   # off
        await wait(350)
        n1 = await js('__pad.pad.effects.length')
        await js('onCollision(new Uint8Array(16))')
        await wait(100)
        n2 = await js('__pad.pad.effects.length')
        await js("document.getElementById('padRumble').click()")   # back on (plays a test rumble)
        check('B03 a bump makes the controller rumble; the Rumble box turns it off', n1 > n0 and fx and fx['strongMagnitude'] == 0.9 and n2 == n1, f'effects {n0}→{n1}→{n2}')

        # B04 racing
        await idle()
        await js("__pad.tap('VIEW')")
        await wait(200)
        mode = (await ev('spheroAgent.controller()'))['mode']
        await js("__pad.set('RT', 1)")
        await wait(700)
        r1 = await bot()
        await js("__pad.stick('L', 1, 0)")
        await wait(600)
        r2 = await bot()
        await js("__pad.stick('L', 0, 0); __pad.set('RT', 0); __pad.set('LT', 1)")
        await wait(1300)
        r3 = await bot()
        await idle(700)
        turned = ((r2['h'] - r1['h'] + 540) % 360) - 180
        rev = ((r3['h'] - r2['h'] + 540) % 360) - 180
        check('B04 racing: RT drives, the left stick steers, holding LT when stopped reverses',
              mode == 'racing' and r1['s'] > 100 and 50 < turned < 110 and abs(abs(rev) - 180) < 15 and r3['s'] > 0,
              f'speed {r1["s"]}, steered {turned:.0f}°, reverse turn {rev:.0f}°')

        # B05 right-stick aim (in arcade) + right-stick click sets forward
        await js("__pad.tap('VIEW'); ")
        await wait(150)
        await js("__pad.tap('VIEW')")   # racing → tank → arcade
        await wait(200)
        mode = (await ev('spheroAgent.controller()'))['mode']
        a0 = await bot()
        await js("__pad.stick('R', 1, 0)")
        await wait(600)
        a1 = await bot()
        await idle(200)
        leds = await js("__bot.leds.slice(-6).join(' | ')")
        turned = ((a1['h'] - a0['h'] + 540) % 360) - 180
        hoff0 = await js('__bot.hOff || 0')
        await js("__pad.tap('R3')")
        await wait(500)
        hoff1 = await js('__bot.hOff')
        # aiming then letting go makes the aimed way forward by itself (like the Sphero app)
        await js("__pad.stick('R', 1, 0)")
        await wait(500)
        off0 = await js('__bot.hOff')
        await js("__pad.stick('R', 0, 0)")
        await wait(1300)
        aim_h = await js('__bot.h')
        p0 = await js('({ x: __bot.x, y: __bot.y })')
        await js("__pad.stick('L', 0, -0.8)")
        await wait(700)
        await js("__pad.stick('L', 0, 0)")
        await idle()
        p1 = await js('({ x: __bot.x, y: __bot.y, h: __bot.h, off: __bot.hOff })')
        import math
        went = math.degrees(math.atan2(p1['x'] - p0['x'], p1['y'] - p0['y'])) % 360
        check('B05 after aiming with the right stick, forward on the left stick goes the aimed way',
              p1['off'] != off0 and min(abs(went - aim_h), 360 - abs(went - aim_h)) < 30,
              f"aimed {aim_h:.0f}°, rolled toward {went:.0f}°")
        check('B05 right stick turns on the spot (tail light on); clicking it sets forward',
              mode == 'arcade' and a1['s'] == 0 and 50 < turned < 110 and '0,1,255' in leds and hoff1 is not None,
              f'turned {turned:.0f}° at speed {a1["s"]}')

        # B06 tank
        await js("__pad.tap('VIEW')")
        await wait(150)
        await js("__pad.tap('VIEW')")   # arcade → racing → tank
        await wait(200)
        t0 = await bot()
        await js("__pad.stick('L', 0, -1); __pad.stick('R', 0, -1)")
        await wait(800)
        t1 = await bot()
        await js("__pad.stick('L', 0, -1); __pad.stick('R', 0, 1)")
        await wait(500)
        t2 = await bot()
        await js("__pad.set('B', 1)")
        await wait(300)
        t3 = await bot()
        await js("__pad.set('B', 0)")
        await idle()
        moved = ((t1['x'] - t0['x']) ** 2 + (t1['y'] - t0['y']) ** 2) ** 0.5
        check('B06 tank: both sticks forward drive, opposite sticks spin, B stops the motors',
              t1['raw'] and t1['raw']['l'] > 100 and moved > 20 and t2['raw'] and t2['raw']['l'] > 0 > t2['raw']['r'] and not t3['raw'],
              f'moved {moved:.0f} cm, raw {t2["raw"]}')
        # tank respects a keep-in fence (without the guard it would be well over 100 cm out; full-power raw motors coast a few cm past the line)
        await js('__bot.x = -120; __bot.y = -120')   # clear of the simulator's box
        await wait(300)
        await js("""(() => { const p = posRaw(); fences.list = [{ type: 'keepin', pts: [{x: p.x - 25, y: p.y - 25}, {x: p.x + 25, y: p.y - 25}, {x: p.x + 25, y: p.y + 25}, {x: p.x - 25, y: p.y + 25}] }]; window.__fc = p; })()""")
        await js("__pad.stick('L', 0, -1); __pad.stick('R', 0, -1)")
        await wait(2500)
        await idle()
        out = await js('(() => { const p = posRaw(); return Math.max(Math.abs(p.x - __fc.x), Math.abs(p.y - __fc.y)); })()')
        await js('fences.list = []')
        check('B06 tank stops at a fence', out < 36, f'{out:.1f} cm from the centre (fence at 25)')

        # B07 turbo
        await js("__pad.tap('VIEW')")   # tank → arcade
        await wait(300)
        await js("__pad.stick('L', 0, -0.6)")
        await wait(400)
        normal = (await bot())['sent']['speed']
        await js("__pad.tap('RB', 80)")
        await wait(150)
        boosted = (await bot())['sent']['speed']
        lvl = (await ev('spheroAgent.controller()'))['turbo']
        await js("__pad.tap('RB', 60)")
        await js("__pad.tap('RB', 60)")
        e0 = await js('__pad.pad.effects.length')
        await js("__pad.tap('RB', 60)")
        await wait(100)
        last = await js('__pad.pad.effects.slice(-1)[0]')
        await idle()
        check('B07 RB turbo bursts to full speed and drains the meter; an empty meter just ticks',
              boosted >= 230 > normal and 60 <= lvl <= 70 and last['weakMagnitude'] == 0.3, f'{normal} → {boosted}, meter {lvl}%')

        # B08 macro pad (start well away from the simulator's box obstacle)
        await js('__bot.x = -120; __bot.y = -120')
        await wait(300)
        await js("__pad.set('VIEW', 1)")
        await js("__pad.tap('LEFT')")
        await js("__pad.set('VIEW', 0)")
        await wait(200)
        rec = (await ev('spheroAgent.controller()'))['macros']['recording']
        await js("__pad.stick('L', 0, -0.8)")
        await wait(700)
        await js("__pad.stick('L', 0.8, 0)")
        await wait(500)
        await idle(400)
        await js("__pad.set('VIEW', 1)")
        await js("__pad.tap('LEFT')")
        await js("__pad.set('VIEW', 0)")
        await wait(300)
        c = await ev('spheroAgent.controller()')
        await js('__bot.x = -120; __bot.y = -120')
        await wait(300)
        p0 = await bot()
        await js("__pad.tap('LEFT')")
        await wait(400)
        playing = (await bot())['mode']
        await wait(1500)
        p1 = await bot()
        moved = ((p1['x'] - p0['x']) ** 2 + (p1['y'] - p0['y']) ** 2) ** 0.5
        check('B08 View+◀ records a macro, ◀ plays it back', rec == 'L' and c['macros']['left'] and c['macros']['left'] > 0.8 and playing == 'replay' and p1['mode'] is None and moved > 15,
              f"saved {c['macros']['left']} s, playing={playing}, replay moved {moved:.0f} cm, after mode={p1['mode']}")
        await js("__pad.tap('LEFT')")
        await wait(300)
        await js("__pad.stick('L', 0, -1)")
        await wait(250)
        stopped = (await bot())['mode']
        await idle()
        check('B08 moving a stick stops a playing macro', stopped is None)

        # B09 drift tricks
        await js("document.getElementById('padTricks').click()")
        await js("__pad.stick('L', 0.7, -0.7)")
        await wait(500)
        hs = []
        await js("__pad.tap('LT', 100)")
        for _ in range(8):
            await wait(90)
            hs.append((await bot())['h'])
        await wait(400)
        s1 = (await ev('spheroAgent.controller()'))['tricks']['score']
        await js("__pad.tap('LT', 100)")
        await wait(1100)
        s2 = (await ev('spheroAgent.controller()'))['tricks']['score']
        await idle()
        sweep = sum((((b - a + 540) % 360) - 180) for a, b in zip(hs, hs[1:]))
        check('B09 a quick LT tap while turning spins the ball; Tricks scores spins and combos', abs(sweep) > 180 and s1 == 1 and s2 == 3,
              f'spin swept {sweep:.0f}°, score {s1} then {s2}')

        # safety: losing the controller stops the ball
        await js("__pad.stick('L', 0, -1)")
        await wait(400)
        await js('__pad.disconnect()')
        await wait(400)
        d = await bot()
        check('a disconnected controller stops the ball', d['s'] == 0)

        check('no errors in the page', not errors, '; '.join(errors[:3]))
        await browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return all(results)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--headed', action='store_true')
    ap.add_argument('--chrome')
    sys.exit(0 if asyncio.run(main(ap.parse_args())) else 1)
