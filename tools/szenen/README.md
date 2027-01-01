# Szenen rendern

Erzeugt die Bilder der Karte mit Blender Cycles (`pip install bpy`, Python 3.13).

```bash
python run.py haus tag 100 80   # Szene, Tageszeit, Größe in %, Samples
```

Szenen: `haus`, `stadt`, `bungalow`. Tageszeiten: `tag`, `abend`, `nacht`. Neben dem
Bild (PNG) entsteht `<szene>.json` mit den Koordinaten der Leitungen für `SZENEN` in
`custom_components/battery_feed_in/frontend/battery-feed-in-card.js`. Die Karte erwartet WebP-Dateien in `custom_components/battery_feed_in/frontend/images/`.

Namen in der Karte: `haus` = `house`, `stadt` = `city`, `tag` = `day`, `abend` =
`evening`, `nacht` = `night`.
