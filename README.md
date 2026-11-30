# X Invader - Thai Translation / แปลภาษาไทย

มอดแปลเกม [X Invader](https://store.steampowered.com/app/2090760/) เป็นภาษาไทยทั้งเกม
ติดตั้งแบบวางไฟล์ ไม่ต้องรันโปรแกรม และไม่แก้ไฟล์ของเกม

**ดาวน์โหลดสำหรับผู้เล่น: [Nexus Mods](https://www.nexusmods.com/mods/1?game_id=11312)** (ดาวน์โหลดได้เมื่อ Nexus อนุมัติหน้าเกม X Invader)
repo นี้เก็บซอร์สโค้ดไว้ให้ตรวจดูหรือ build เอง

A complete Thai translation of X Invader, drop-in, no game file changed.
**Players: download it from [Nexus Mods](https://www.nexusmods.com/mods/1?game_id=11312)** (downloadable once Nexus approves the X Invader game page). This repo holds the source.

## How it works

- `winhttp.dll` + `doorstop_config.ini` = [Unity Doorstop 4.4.0](https://github.com/NeighTools/UnityDoorstop),
  unmodified. At game start it runs `XInvaderThai/XInvaderThai.Loader.dll`.
- `loader/`: reads the game's `Assembly-CSharp.dll`, inserts 4 hook calls **in memory** with Mono.Cecil
  and loads the result. No game file is written. On any error it loads nothing and the game runs unmodded.
- `plugin/`: the mod itself.
  - Thai goes into an unused BGDatabase language column, plus a `th` field in the Dialogue System.
  - It adds "Thai" to the language list.
  - It builds a TextMeshPro font at runtime from a Thai TTF.
  - `FitGuard` shrinks Thai text that would overflow its box.
- `vendor/Mono.Cecil.game.dll`: Mono.Cecil 0.10.4 with one call replaced. The game's trimmed mscorlib lacks
  `StrongNameKeyPair.PublicKey` (`tools/cecilcheck`).

## Layout

| Folder | What |
|---|---|
| `plugin/`, `loader/` | C# (net472, compiled against the game's own `Managed/` assemblies) |
| `tools/` | Python pipeline: text units, translation batches, word segmentation, PUA font baking, build, package |
| `translations/` | The Thai translation (`th_units.json`, keyed by unit id), UI labels, style guide, word list |
| `fonts/` | Kanit Medium (OFL) |
| `vendor/` | Doorstop and Mono.Cecil builds with their licences |
| `release/` | Player README, licence notices, Nexus page text and images |
| `installer/` | The old 1.0.0 installer (no longer shipped) |

Not included, and never will be: the game's own text (`data/`), decompiled game code, game files.

## Build

Needs the game installed, Python 3 with `pythainlp fonttools uharfbuzz UnityPy`, and the .NET SDK.

```bash
dotnet build loader -c Release /p:GameDir="<game folder>"
dotnet build plugin -c Release /p:GameDir="<game folder>"
set XINVADER_GAME_DIR=<game folder>
python -m tools.build --deploy        # build th.json + font and copy the mod into the game
python -m tools.package               # dist/release/XInvaderThai-<version>.zip
```

`data/` (the game's own text, needed by the pipeline, never committed) is made from your own copy of
the game. `python -m tools.build --deploy --dump` turns on the plugin's dump mode, which writes
`bg.json` / `dialogue.json` into `XInvaderThai/dump/` at game start. `tools/dlgdump.py` (UnityPy) and
`python -m tools.units` turn them into `data/units.json`.

## Licence

MIT, see [LICENSE](LICENSE). The fonts (OFL 1.1), Unity Doorstop (LGPL 2.1) and Mono.Cecil (MIT) keep
their own licences. X Invader is (c) ALLAF GAMES. This is an unofficial fan translation, not affiliated
with or endorsed by ALLAF GAMES. The translation was made with AI (Claude) and tested in game.
