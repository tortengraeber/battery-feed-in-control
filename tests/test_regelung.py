"""Die Regelung mit simulierten Speichern."""

import random


async def test_mit_schalter(haus):
    """Speicher mit Schalter, mindestens 100 W, träge."""
    x = await haus.start(lo=100, schalter=True, grenzen={"device_min": 100})
    await x.setze("interval", 120)
    await x.setze("pv_min", 0)
    await x.tick()
    assert x.gerufen() == [] and x.status.state == "paused"
    await x.setze("mode", "fixed")
    await x.tick()
    assert x.gerufen() == ["ein", 200] and x.status.state == "feeding"
    await x.tick(900)
    assert x.gerufen() == [], "kein erneutes Senden"
    await x.setze("fixed", 150)
    assert x.gerufen() == [150], "Senken sofort"
    await x.setze("fixed", 300)
    assert x.gerufen() == [] and x.status.attributes["pending"] == 300
    await x.tick()
    assert x.gerufen() == [300]
    await x.setze("fixed", 50)
    assert x.gerufen() == [100], "auf kleinste Leistung angehoben"
    await x.setze("fixed", 0)
    assert x.gerufen() == ["aus"] and x.status.state == "idle"
    await x.setze("fixed", 200)
    await x.tick()
    x.gerufen()
    x.taub = True
    await x.setze("fixed", 250)
    await x.tick(1500)
    assert x.gerufen() == [250] * 3, "nicht übernommener Wert: alle 10 min"
    x.taub = False
    await x.setze("fixed", 200)


async def test_akkuschutz(haus):
    x = await haus.start(lo=100, schalter=True, grenzen={"device_min": 100})
    await x.setze("pv_min", 0)
    await x.setze("mode", "fixed")
    await x.tick(300)
    x.gerufen()
    for akku, pv, befehle, status in (
        (15, 0, ["aus"], "battery_locked"),
        (18, 0, [], "battery_locked"),
        (18, 220, ["ein"], "solar_only"),
        (18, 137, [130], "solar_only"),
        (18, 60, ["aus"], "battery_locked"),
        (20, 60, ["ein", 200], "feeding"),
    ):
        x.world(0, akku, pv)
        await x.tick(600)
        assert (x.gerufen(), x.status.state) == (befehle, status), (akku, pv)
    x.st.async_set("sensor.ak", "unavailable")
    await x.tick(600)
    assert x.gerufen() == [], "Ladestand fehlt: Zustand bleibt"
    x.world(0, 10, 300)
    await x.setze("passthrough", False)
    await x.tick(600)
    assert x.watt == 0, "ohne Durchleiten"


async def test_zeitplan(haus):
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("type_2", "off")
    await x.setze("mode", "schedule")
    for (hh, mm), n in {(17, 0): 250, (22, 0): 100, (3, 0): 100, (6, 0): 200, (8, 55): 200, (9, 0): 0}.items():
        await x.until(hh, mm)
        await x.tick()
        assert x.watt == n, (hh, mm)
    # Beginn und Reihenfolge sind frei
    await x.setze("start_4", "10:00:00")
    await x.until(10, 1)
    await x.tick()
    assert x.watt == 100 and x.status.attributes["section"] == 4


async def test_pv_mindestwert(haus):
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("mode", "fixed")
    await x.tick()
    assert x.watt == 200
    await x.setze("pv_min", 150)
    assert x.watt == 0 and x.status.state == "waiting_for_sun", "sofort neu bewertet"

    async def folge(pv, n):
        x.world(pv=pv)
        r = []
        for _ in range(n):
            await x.tick()
            r.append(x.watt)
        return r

    assert (await folge(160, 2))[-1] == 200
    assert (await folge(20, 2))[-1] == 0
    await x.setze("pv_delay", 3)
    assert await folge(160, 4) == [0, 0, 0, 200]
    assert set(await folge(90, 8)) == {200}
    await folge(20, 2)
    await folge(90, 1)
    assert await folge(20, 2) == [200, 200], "kurze Wolken"
    assert (await folge(20, 2))[-1] == 0
    assert set(await folge(100, 8)) == {0}
    await x.until(19)
    x.world(pv=0)
    await x.tick()
    assert x.watt == 200, "abends gilt der Mindestwert nicht"
    await x.until(8)
    await x.tick()
    assert x.watt == 0
    x.st.async_set("sensor.pv", "unavailable")
    await x.tick(600)
    assert x.watt == 0, "Sensor fehlt: Zustand bleibt"
    x.world(400)
    await x.setze("mode", "automatic")
    await x.tick(300)
    assert x.watt == 0, "gilt auch in der Automatik"


async def test_automatik(haus):
    x = await haus.start(lo=100, schalter=True, grenzen={"device_min": 100})
    await x.setze("pv_min", 0)
    await x.setze("interval", 120)
    await x.setze("min", 100)
    await x.setze("average", 0)
    x.world(30)
    await x.tick(5)
    x.zahl(200)
    x.st.async_set("switch.sw", "on")
    await x.setze("mode", "automatic")

    async def eine_runde(bezug):
        x.world(30)
        await x.tick(130)
        x.gerufen()
        x.world(bezug)
        await x.tick(5)
        return x.gerufen()

    assert await eine_runde(330) == [400], "höchstens +200 je Schritt"
    assert await eine_runde(-200) == [170]
    assert await eine_runde(45) == [], "innerhalb der Toleranz"
    assert await eine_runde(-500) == [100], "Minimum"
    x.world(200)
    await x.tick(300)
    assert x.gerufen() == [270, 440], "Abstand 2 min"
    x.zahl(780)
    x.world(500)
    await x.tick(150)
    assert x.gerufen()[-1:] == [800], "Maximum"
    x.st.async_set("sensor.nz", "unavailable")
    await x.tick(240)
    assert x.gerufen() == [], "Smartmeter kurz weg: halten"
    assert x.status.attributes["smart_meter"] == "missing"
    await x.tick(300)
    assert x.gerufen() == [100], "Smartmeter lange weg: Minimum"
    x.st.async_set("switch.sw", "unavailable")
    await x.tick(300)
    assert x.gerufen() == [] and x.status.state == "unavailable_source"
    x.st.async_set("switch.sw", "on")
    await x.setze("mode", "off")
    assert x.gerufen() == ["aus"] and x.status.state == "off"


async def test_ohne_schalter(haus):
    """Speicher, der sich auf 0 W stellen lässt."""
    x = await haus.start(hi=1200)
    await x.setze("pv_min", 0)
    await x.setze("interval", 10)
    await x.setze("mode", "fixed")
    await x.tick()
    for k, v, erwartet in (("fixed", 1000, 800), ("device_max", 1200, 1000), ("fixed", 3000, 1200),
                           ("device_step", 50, 1200), ("fixed", 130, 150), ("device_step", 10, 130),
                           ("fixed", 0, 0)):
        await x.setze(k, v)
        await x.tick()
        assert x.watt == erwartet, (k, v)
    await x.setze("device_max", 5000)
    await x.setze("fixed", 3000)
    await x.tick()
    assert x.watt == 1200, "die Grenze der Entität gilt immer"
    await x.setze("mode", "off")
    x.gerufen()
    await x.tick(180)
    assert x.gerufen() == [] and x.watt == 0
    await x.setze("step", 5000)
    await x.setze("mode", "automatic")

    await x.setze("average", 0)

    async def einmal(bezug):
        x.world(30)
        await x.tick(20)
        x.world(bezug)
        await x.tick(5)
        return x.watt

    assert await einmal(530) == 500, "in einem Schritt"
    assert await einmal(-480) == 0, "kaum Verbrauch: ganz aus"
    assert await einmal(60) == 50, "30 W nötig, Gerät kann ab 50"
    assert await einmal(10) == 50


async def test_zaehler_umgekehrt_in_kw(haus):
    x = await haus.start(umgekehrt=True, einheit="kW", solar=False)
    await x.setze("step", 5000)
    await x.setze("interval", 600)
    x.world(230, 60)
    await x.tick(30)
    await x.setze("mode", "automatic")
    assert x.watt == 200
    x.world(-120)
    await x.tick(615)
    assert x.watt == 50
    x.world(400, 15)
    await x.tick(900)
    assert x.watt == 0, "Akkuschutz ohne Solarsensor"


async def test_ohne_smartmeter(haus):
    x = await haus.start(netz=False, einheit="kW")
    x.world(None, 60, 400)
    await x.setze("mode", "fixed")
    await x.tick(180)
    assert x.watt == 200, "PV-Mindestwert mit kW"
    await x.setze("mode", "automatic")
    await x.tick(300)
    assert x.watt == 0 and x.status.attributes["smart_meter"] == "none"
    await x.setze("min", 120)
    await x.tick(300)
    assert x.watt == 120


async def test_input_number(haus):
    x = await haus.start(nummer="input_number.speicher")
    await x.setze("pv_min", 0)
    await x.setze("mode", "fixed")
    await x.tick()
    assert x.watt == 200
    await x.setze("mode", "off")
    assert x.watt == 0


async def test_abschnitte_mit_automatik(haus):
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("step", 5000)
    await x.setze("target", 40)
    await x.setze("max", 700)
    await x.setze("copy_automatic", None)
    assert [float(x.wert(f"{k}_{i}")) for i in (1, 2, 3, 4) for k in ("target", "min", "max")] == [40, 0, 700] * 4
    for i, (ziel, hi) in enumerate(((0, 300), (100, 800)), 2):
        await x.setze(f"target_{i}", ziel)
        await x.setze(f"max_{i}", hi)
        await x.setze(f"type_{i}", "automatic")
    for stunde, soll in ((18, 700), (10, 300)):
        await x.setze("mode", "pause")
        x.world(400, 60, 300)
        await x.until(stunde)
        await x.tick(15)
        x.zahl(400)
        await x.setze("mode", "schedule")
        assert x.watt == soll, stunde
    await x.setze("reset", None)
    assert x.wert("mode") == "pause" and float(x.wert("max_2")) == 800


async def test_fehler_beim_senden(haus, caplog):
    x = await haus.start()
    await x.setze("pv_min", 0)
    x.fehler = True
    await x.setze("mode", "fixed")
    await x.tick(600)
    assert 2 <= len(x.gerufen()) <= 4, "wird wiederholt, aber nicht ständig"
    assert "nicht gesetzt" in caplog.text
    x.fehler = False
    await x.tick(600)
    assert x.watt == 200


async def test_mittelwert(haus):
    """Kurze Spitzen zählen nur anteilig, nach einem Ausfall wird neu gesammelt."""
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("average", 20)
    await x.setze("step", 5000)
    x.world(30)
    await x.setze("mode", "automatic")
    await x.tick(300)
    assert x.watt == 0
    x.world(530)
    await x.tick(5)
    assert x.watt == 100, "ein Fünftel von 500 W"
    x.st.async_set("sensor.nz", "unavailable")
    await x.tick(200)
    x.world(530)
    await x.tick(10)
    assert x.watt == 100
    await x.tick(10)
    assert x.watt == 600


async def test_halber_tag(haus):
    """Wechselnde Last, der Speicher folgt."""
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("step", 5000)
    await x.setze("interval", 20)
    await x.setze("mode", "automatic")
    random.seed(1)
    bezug = last_summe = n = 0
    for m in range(1080):
        t = m // 6
        last = 180 + (120 if (t // 17) % 2 else 0) + (900 if t % 97 < 4 else 0) + random.randint(-15, 15)
        g = last - x.watt
        bezug += max(g, 0)
        last_summe += last
        x.world(g, 60, 300)
        await x.tick(10)
        n += len(x.gerufen())
    assert bezug < last_summe * 0.4
    assert n < 120
