#!/usr/bin/env python3
"""Tests for two robots in one page (backlog B47), with two simulated Sphero Minis and a simulated controller.

    python3 tests/multi_robot_test.py        # add --headed to watch, --chrome PATH to use an installed Chrome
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

        async def row(rid):
            return pg.locator(f'[data-robot="{rid}"]')

        moved = lambda a, b: ((a['x'] - b['x']) ** 2 + (a['y'] - b['y']) ** 2) ** 0.5

        # --- connecting two robots ---
        await pg.click('#btnConnect')
        await wait(2000)
        await js('__bots[0].x = -100; __bots[0].y = -100; __bots[1].x = 100; __bots[1].y = -100')
        label = await pg.inner_text('#btnConnect')
        await js('window.__pick = 0')               # the person picks robot A again in the chooser
        await pg.click('#btnConnect')
        await wait(500)
        refused = 'already connected' in await pg.inner_text('#log') and len(await ev('spheroAgent.robots()')) == 1
        await pg.click('#btnConnect')            # "Connect another", picking the other robot
        await wait(2000)
        rs = await ev('spheroAgent.robots()')
        check('"Connect another" adds a second robot instead of replacing the first', label == 'Connect another' and len(rs) == 2 and all(r['connected'] for r in rs),
              ', '.join(f"{r['id']}: {r['device']} ({r['label']})" for r in rs))
        leds_b = await js("__bots[1].leds.join(' | ')")
        sample_b = await js("robots[1].st.lastSample")
        check('the second robot gets its own colour (green) and its own sensor stream', '0,14,0,255,0' in leds_b and 'posX' in sample_b and 'yaw' in sample_b,
              f"position {sample_b.get('posX', 0):.1f}, {sample_b.get('posY', 0):.1f}")
        await pg.click('#btnConnect')            # a third
        await wait(300)
        check('picking a robot that is already connected is refused; two robots is the limit for now', refused and 'Up to 2 robots' in await pg.inner_text('#log') and len(await ev('spheroAgent.robots()')) == 2)

        # --- details: the Power, Device, Sensor stream, 3D, Collision and Link health panels follow "Show details" ---
        await (await row('b')).locator('.rbView').click()
        await wait(2500)
        info_b = await pg.inner_text('#info')
        posx_b = await js("+document.getElementById('v_posX').textContent")
        badges = await js("[...document.querySelectorAll('.viewBadge')].map(b => (b.hidden ? '' : b.textContent)).join('|')")
        volt_b = await pg.inner_text('#volt')
        rate_b = await js("sensorRate(robots[1].st.sensorTimes)")
        check('"Show details" on B: the Device, Power and Sensor stream panels show robot B', 'SM-TEST2' in info_b and abs(posx_b - 100) < 2 and badges.count('Green') == 8 and 'V' in volt_b and rate_b > 5,
              f"device {'SM-TEST2' in info_b}, posX {posx_b}, {badges.count('Green')} badges, {volt_b}, {rate_b:.1f} Hz")
        # the Aim & lights and Motor test panels act on the shown robot too
        la, lb = await js('[__bots[0].leds.length, __bots[1].leds.length]')
        await js("(() => { const i = document.getElementById('ledColor'); i.value = '#ff0000'; i.dispatchEvent(new Event('input')); i.dispatchEvent(new Event('change')); })()")
        await js("(() => { const i = document.getElementById('backLed'); i.value = 200; i.dispatchEvent(new Event('input')); })()")
        await wait(300)
        led_b, led_a = await js(f'[__bots[1].leds.slice({lb}), __bots[0].leds.slice({la})]')
        h0 = await js('[__bots[0].cmdH, __bots[1].cmdH]')
        await js("(() => { const i = document.getElementById('aim'); i.value = 90; i.dispatchEvent(new Event('input')); })()")
        await wait(400)
        h1 = await js('[__bots[0].cmdH, __bots[1].cmdH]')
        await pg.click('#btnSetForward')
        await wait(400)
        await pg.click('#btnMotorRun')
        await wait(300)
        raw = await js('[__bots[0].raw, __bots[1].raw]')
        await wait(1000)
        check('Aim & lights and Motor test act on the robot picked with "Show details"',
              '0,14,255,0,0' in led_b and '0,1,200' in led_b and not any(x in led_a for x in ('0,14,255,0,0', '0,1,200')) and h1[1] == 90 and h1[0] == h0[0] and raw[1] and not raw[0],
              f"B lights {led_b[-3:]}, A lights {led_a[-2:]}, aim {h0} → {h1}, motors {raw}")
        # colours are exclusive: robot A can't take B's red
        await (await row('a')).locator('.rbView').click()
        await wait(1500)
        la = await js('__bots[0].leds.length')
        await js("(() => { const i = document.getElementById('ledColor'); i.value = '#ff2000'; i.dispatchEvent(new Event('input')); i.dispatchEvent(new Event('change')); })()")
        await pg.click('[data-color="#ff0000"]')
        await wait(300)
        note = await pg.inner_text('#ledNote')
        led_a = await js(f'__bots[0].leds.slice({la})')
        ui = await js("document.getElementById('ledColor').value")
        await js("(() => { const i = document.getElementById('ledColor'); i.value = '#ffff00'; i.dispatchEvent(new Event('input')); i.dispatchEvent(new Event('change')); })()")   # a free colour is fine
        await wait(300)
        ok_free = '0,14,255,255,0' in await js(f'__bots[0].leds.slice({la})')
        check('colours are exclusive: robot A is refused B\'s red (picker and Red button), a free colour works',
              'too close' in note and not any(x.startswith('0,14,255,') and x.endswith(',0') and x != '0,14,255,255,0' for x in led_a) and ui != '#ff2000' and ok_free,
              f"note '{note[:50]}', A picker shows {ui}")
        await js("setRobotColour(robots[0], '#00a2ff')")
        await (await row('b')).locator('.rbColour').evaluate("el => { el.value = '#00b0ff'; el.dispatchEvent(new Event('change')); }")
        await wait(300)
        check('the Robots card refuses a clashing colour too', (await ev('spheroAgent.robots()'))[1]['colour'] == '#ff0000')
        await js("setRobotColour(robots[1], '#00ff00')")
        await wait(200)
        info_a = await pg.inner_text('#info')
        posx_a = await js("+document.getElementById('v_posX').textContent")
        check('and back to robot A', 'SM-TEST\n' in info_a + '\n' and 'SM-TEST2' not in info_a and abs(posx_a + 100) < 2, f"posX {posx_a}")

        # --- driving: the controls drive the picked robot only ---
        b0 = await bots()
        await pg.keyboard.down('KeyW')
        await wait(800)
        await pg.keyboard.up('KeyW')
        await wait(500)
        b1 = await bots()
        check('the controls drive robot A to begin with', moved(b0[0], b1[0]) > 20 and moved(b0[1], b1[1]) < 1, f"A moved {moved(b0[0], b1[0]):.0f} cm, B {moved(b0[1], b1[1]):.0f} cm")
        await (await row('b')).locator('.rbDrive').click()
        await wait(300)
        badge = await pg.inner_text('#driveRobot')
        await pg.keyboard.down('KeyW')
        await wait(800)
        await pg.keyboard.up('KeyW')
        await wait(500)
        b2 = await bots()
        check('"Drive this" moves the keys to robot B (and the Drive panel says so)', moved(b1[1], b2[1]) > 20 and moved(b1[0], b2[0]) < 1 and 'Green' in badge,
              f"B moved {moved(b1[1], b2[1]):.0f} cm, A {moved(b1[0], b2[0]):.0f} cm, badge '{badge}'")
        # boost: B gets the start-up kick from rest
        await js('__pad.connect()')
        await wait(200)
        await js("window.__sp = []; window.__spT = setInterval(() => __sp.push(__bots[1].cmdS), 40); __pad.stick('L', 0, -0.3)")
        await wait(900)
        await js("__pad.stick('L', 0, 0); clearInterval(__spT)")
        sp = await js('__sp.filter(v => v > 0)')
        await wait(400)
        check('robot B gets the start-up boost (a kick, then the asked speed)', sp and max(sp) == 100 and sp[-1] < 100, f"speeds {sorted(set(sp))}")
        # the Xbox controller drives B too, in every mode
        b3 = await bots()
        await js("padSetMode('racing'); __pad.set('RT', 1)")
        await wait(700)
        await js("__pad.set('RT', 0)")
        await wait(400)
        b4 = await bots()
        await js("padSetMode('tank'); __pad.stick('L', 0, -1); __pad.stick('R', 0, 1)")
        await wait(400)
        tank = await bots()
        await js("__pad.stick('L', 0, 0); __pad.stick('R', 0, 0)")
        await wait(1200)
        tank_off = await bots()
        await js("padSetMode('arcade')")
        check('the Xbox controller drives robot B (racing and tank too)', moved(b3[1], b4[1]) > 15 and moved(b3[0], b4[0]) < 1 and tank[1]['raw'] and not tank[0]['raw'] and not tank_off[1]['raw'],
              f"racing moved B {moved(b3[1], b4[1]):.0f} cm, tank raw {tank[1]['raw']}")

        # --- aiming never leaves a robot undrivable ---
        await js("selectDriveRobot('a'); selectViewRobot('a')")
        await wait(300)
        await js("(() => { const i = document.getElementById('aim'); i.value = 45; i.dispatchEvent(new Event('input')); })()")
        await wait(300)
        aiming = await js('state.aiming')
        await js("selectViewRobot('b')")          # the panel moves on without "Set as forward"
        await wait(300)
        c0 = await bots()
        await pg.keyboard.down('KeyW')
        await wait(700)
        await pg.keyboard.up('KeyW')
        await wait(400)
        c1 = await bots()
        await js("selectViewRobot('a')")
        await js("(() => { const i = document.getElementById('aim'); i.value = 90; i.dispatchEvent(new Event('input')); })()")
        await wait(300)
        await pg.keyboard.down('KeyW')             # steering straight after aiming
        await wait(700)
        await pg.keyboard.up('KeyW')
        await wait(400)
        c2 = await bots()
        check('aiming never blocks driving (moving the panel on, or just steering, ends it)', aiming and moved(c0[0], c1[0]) > 15 and moved(c1[0], c2[0]) > 15 and not await js('state.aiming'),
              f"moved {moved(c0[0], c1[0]):.0f} cm, then {moved(c1[0], c2[0]):.0f} cm")
        await js("selectDriveRobot('b')")
        await wait(200)

        # --- Tab swaps which robot the keys drive, and the panels follow ---
        await js("selectDriveRobot('a'); selectViewRobot('a')")
        await pg.locator('body').click(position={'x': 5, 'y': 5})
        await pg.keyboard.press('Tab')
        await wait(300)
        t1 = await js("[driveTarget().id, viewR().id]")
        await pg.keyboard.press('Tab')
        await wait(300)
        t2 = await js("[driveTarget().id, viewR().id]")
        check('Tab swaps the driven robot (and the details follow)', t1 == ['b', 'b'] and t2 == ['a', 'a'], f"{t1} then {t2}")
        await js("selectDriveRobot('b')")
        await wait(200)

        # --- STOP stops both ---
        await pg.click('#agentPill')
        await js('spheroAgent.roll(0, 90, 3000); 1')
        await pg.keyboard.down('KeyW')
        await wait(500)
        both = await bots()
        await pg.keyboard.press('Space')
        await pg.keyboard.up('KeyW')
        await wait(300)
        stopped = await bots()
        check('STOP (Space) stops both robots', both[0]['s'] > 0 and both[1]['s'] > 0 and stopped[0]['s'] == 0 and stopped[1]['s'] == 0, f"before {both[0]['s']}/{both[1]['s']}")

        # --- identify, set forward, rename, colour ---
        n = await js('__bots[1].leds.length')
        await (await row('b')).locator('.rbIdent').click()
        await wait(1200)
        flashes = await js(f"__bots[1].leds.slice({n})")
        await (await row('b')).locator('.rbFwd').click()
        await wait(300)
        h_off = await js('__bots[1].hOff')
        check('Identify flashes robot B\'s lights; Set forward resets its heading', flashes.count('0,14,255,255,255') >= 3 and '0,14,0,255,0' in flashes[-2:] and h_off is not None)
        lab = (await row('b')).locator('.rbLabel')
        await lab.fill('Speedy')
        await lab.press('Enter')
        await (await row('b')).locator('.rbColour').evaluate("el => { el.value = '#ffff00'; el.dispatchEvent(new Event('change')); }")
        await wait(300)
        rs = await ev('spheroAgent.robots()')
        meta = await js("JSON.parse(localStorage.getItem('sphero.robots.meta'))")
        check('a robot can be renamed and recoloured (remembered for next time)', rs[1]['label'] == 'Speedy' and rs[1]['colour'] == '#ffff00' and meta.get('mock456', {}).get('label') == 'Speedy'
              and (await js("__bots[1].leds.slice(-1)[0]")) == '0,14,255,255,0')

        # --- disconnect / reconnect ---
        await js('__bots[0].x = -100; __bots[0].y = -100')   # clear of the simulator's box
        await (await row('b')).locator('.rbDisc').click()
        await wait(600)
        rs = await ev('spheroAgent.robots()')
        b5 = await bots()
        await pg.keyboard.down('KeyW')
        await wait(600)
        await pg.keyboard.up('KeyW')
        await wait(400)
        b6 = await bots()
        check('when robot B disconnects the controls go back to robot A', not rs[1]['connected'] and rs[0]['driving'] and moved(b5[0], b6[0]) > 10)
        await (await row('b')).locator('.rbRecon').click()
        await wait(1500)
        rs = await ev('spheroAgent.robots()')
        check('Reconnect brings robot B back', rs[1]['connected'] and rs[1]['label'] == 'Speedy')
        if args.screenshot:
            await pg.screenshot(path=args.screenshot, clip=await pg.locator('#robotsCard').bounding_box())

        check('no errors in the page', not errors, '; '.join(errors[:3]))
        await browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return all(results)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--headed', action='store_true')
    ap.add_argument('--chrome')
    ap.add_argument('--screenshot')
    sys.exit(0 if asyncio.run(main(ap.parse_args())) else 1)
