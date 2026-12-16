# 🧙 Wizard Desk

A medieval wizard's laboratory floating in space, as a living Windows desktop:
an animated night-time lab wallpaper, neon-arcane widgets with live game deals
and world news, and a crimson wand cursor. Built to stay light: the whole
setup idles at a few percent CPU.

![Wizard Desk](docs/wallpaper.gif)

## ✨ Features

- **Animated wallpaper:** a 20-second seamless loop rendered in Godot 4: flickering candles,
  bubbling potions, a spinning sigil on the laptop, Tesla-coil lightning, drifting
  nebula and shooting stars through the tower window.
- **Live widgets (Rainmeter):**
  - *Merchant's Ledger:* PC game discounts from Steam, GOG, Humble and Epic
  - *Gifts of the Realm:* games that are free to keep right now
  - *Chronicles:* headlines by region: Kenya, Africa, World, Europe, Asia, Americas, Gaming
  - Click any line to open the deal or article
- **Crimson wand cursors:** a custom pointer, link and text cursor, plus an animated spinning busy cursor.
- **Python feeder:** a tiny background service using only the Python standard library.
- **Docker-ready:** the feeder runs anywhere with one command.

## 🏗️ How it works

```
News feeds + deal APIs  ->  Python feeder  ->  small text files over HTTP  ->  Rainmeter widgets
Godot scene  ->  rendered once to lab.mp4  ->  Lively Wallpaper (pauses when apps are maximised)
PNG art  ->  make_cursor.py  ->  Windows cursor scheme
```

The feeder wakes every 30 minutes, downloads RSS feeds and game-deal APIs, cleans
the results and writes one small file per widget. A built-in web server
(`http://127.0.0.1:8765`) hands the files to Rainmeter. Python never draws
anything, and the wallpaper is a pre-rendered video, which is why the desktop stays light.

## 📁 Project structure

```
feeder/       Python service: config, downloader, news, deals, writer, server
rainmeter/    Widget skins + build_skins.py (generates the repetitive .ini files)
godot/        The lab scene (lab.gd + art) and the rendered lab.mp4
cursors/      Cursor art, built .cur/.ani files and install.inf
docker/       Dockerfile + compose.yaml
docs/         Screenshots and demo
```

## 🚀 Install (Windows)

**You need:** Python 3.12+, Rainmeter, Lively Wallpaper (Microsoft Store).

1. **Feeder:** double-click `feeder/start_feeder.bat`. To start it with Windows, put a
   shortcut to it in your Startup folder (`Win + R` → `shell:startup`).
   Check it at <http://127.0.0.1:8765/>.
2. **Widgets:** link the skin folder into Rainmeter, build the skins, then load
   `WizardDesk/Deals`, `Free` and `News` from Rainmeter → Manage:
   ```powershell
   New-Item -ItemType Junction -Path "$HOME\Documents\Rainmeter\Skins\WizardDesk" -Target "$PWD\rainmeter\WizardDesk"
   cd rainmeter; python build_skins.py
   ```
3. **Wallpaper:** in Lively, choose **Add Wallpaper** → `godot/lab.mp4`. In Settings → Performance,
   set *maximised* and *fullscreen* to **Pause**.
4. **Cursors:** right-click `cursors/built/install.inf` → **Install**, then pick
   *Wizard Wand Crimson* in Mouse settings → Pointers.

## 🐳 Run the feeder with Docker

```powershell
cd docker
docker compose up -d --build
docker compose logs -f
```

The container serves the same files on port 8765, so the widgets work unchanged.
To run it on another machine, change the port line in `compose.yaml` to `"8765:8765"`
and set `Server=` in `rainmeter/WizardDesk/@Resources/Variables.inc` to that machine's address.

## 🛠️ Built with

Python (standard library) · Rainmeter · Godot 4 (GDScript) · Lively Wallpaper ·
Docker · Pillow · ffmpeg

## 🙏 Credits

- **Fonts:** [Cinzel](https://fonts.google.com/specimen/Cinzel) and
  [EB Garamond](https://fonts.google.com/specimen/EB+Garamond), SIL Open Font License
- **Game deals:** [CheapShark API](https://www.cheapshark.com/) ·
  **Giveaways:** [GamerPower API](https://www.gamerpower.com/)
- **News:** public RSS feeds from Capital FM, The Standard, BBC News, Al Jazeera,
  PC Gamer and Rock Paper Shotgun (headlines link to the original articles)
- **Art:** room, space, sigil and cursor artwork generated with AI image tools,
  then edited and animated by me

## 📚 What I learned

- Python: modules, functions, dictionaries and lists, error handling, XML and JSON parsing,
  HTTP requests, threads, a small web server, environment variables, editing binary files
- Windows: background processes, Startup folder, junctions, cursor schemes
- Rainmeter skinning, regular expressions and generating config files with code
- Godot 2D drawing, additive light blending, seamless animation loops, rendering to video
- Docker images and Compose, ports and network safety
- Git workflow, step by step, one module per commit

## 🗺️ Roadmap

- [ ] Host the feeder online (Docker on a small cloud server)
- [ ] iPhone web app (installable PWA) with the same feeds
- [ ] Voting: rate stories so the ones you care about rise to the top

---

Made by **Musa Maro** · [github.com/4ghost20](https://github.com/4ghost20)