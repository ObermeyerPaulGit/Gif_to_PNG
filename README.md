# GIF zu PNG

Kleines Konsolenprogramm zum Umwandeln von GIF-Dateien in PNG.

Unterstuetzt:

- einzelne GIF-Dateien
- ganze Ordner mit GIF-Dateien
- animierte GIFs als erstes PNG-Frame oder als alle Einzel-Frames

## Voraussetzungen

- Python 3
- Pillow

## Start

```powershell
py .\gif_zu_png.py "C:\Pfad\zu\bild.gif"
```

Die PNG-Datei wird dabei standardmaessig neben der GIF-Datei erstellt.

Wenn du das Skript ohne Pfad startest, fragt es dich den Pfad direkt in der Konsole ab:

```powershell
py .\gif_zu_png.py
```

Alternativ unter Windows direkt ueber die Batch-Datei:

```powershell
.\gif_zu_png.bat "C:\Pfad\zu\bild.gif"
```

## Ordner verarbeiten

```powershell
py .\gif_zu_png.py "C:\Pfad\zu\gif_ordner"
```

Dabei werden alle GIF-Dateien im Ordner und in Unterordnern gesucht. Die Ergebnisse landen standardmaessig in einem neuen Ordner wie `gif_ordner_png`.

## Eigenen Ausgabeort setzen

```powershell
py .\gif_zu_png.py "C:\Pfad\zu\bild.gif" --output "C:\Pfad\zu\ausgabe"
py .\gif_zu_png.py "C:\Pfad\zu\bild.gif" --output "C:\Pfad\zu\bild.png"
py .\gif_zu_png.py "C:\Pfad\zu\gif_ordner" --output "C:\Pfad\zu\png_ordner"
```

## Alle Frames einer Animation exportieren

```powershell
py .\gif_zu_png.py "C:\Pfad\zu\animation.gif" --all-frames
py .\gif_zu_png.py "C:\Pfad\zu\gif_ordner" --all-frames
```

Bei animierten GIFs wird dann fuer jede GIF ein Ordner mit nummerierten PNG-Dateien erzeugt.

## V2: Immer alle Frames in eigene Ordner

Die V2 arbeitet standardmaessig immer frame-basiert:

- eine GIF mit 4 Frames wird zu 4 PNG-Dateien
- jede GIF bekommt ihren eigenen Ausgabeordner
- auch eine GIF mit nur 1 Frame bekommt ihren eigenen Ordner

Beispiele:

```powershell
py .\gif_zu_png_v2.py "C:\Pfad\zu\animation.gif"
py .\gif_zu_png_v2.py "C:\Pfad\zu\gif_ordner"
.\gif_zu_png_v2.bat "C:\Pfad\zu\animation.gif"
```

Standardausgabe:

- Einzeldatei: `animation_frames`
- Ordner: `gif_ordner_frames`

Bei einem Ordnerlauf bekommt jede gefundene GIF darin nochmals ihren eigenen Unterordner, zum Beispiel `gif_ordner_frames\unterordner\mein_gif_frames`.
