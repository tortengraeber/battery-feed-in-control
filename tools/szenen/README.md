# Szenen rendern

Erzeugt die Bilder der Karte mit Blender Cycles (`pip install bpy`, Python 3.13).

```bash
python run.py haus tag 100 80   # Szene, Tageszeit, Größe in %, Samples
```

Szenen: `haus`, `stadt`, `bungalow`. Tageszeiten: `tag`, `abend`, `nacht`. Neben dem
Bild (PNG) entsteht `<szene>.json` mit den Koordinaten der Leitungen für `SZENEN` in
`www/battery-feed-in-card.js`. Die Karte erwartet WebP-Dateien in `www/battery-feed-in/`.

Namen in der Karte: `haus` = `house`, `stadt` = `city`, `tag` = `day`, `abend` =
`evening`, `nacht` = `night`.
