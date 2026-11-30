"""Where everything lives. Paths are anchored to the project root, not the current directory."""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = Path(os.environ.get("XINVADER_GAME_DIR", r"D:\SteamLibrary\steamapps\common\X Invader"))
MOD_GAME_DIR = GAME_DIR / "XInvaderThai"

DATA_DIR = PROJECT_ROOT / "data"  # git-ignored: the game's own English/Korean text (from the plugin dump)
BG_DUMP = DATA_DIR / "bg.json"
DLG_DUMP = DATA_DIR / "dialogue.json"

TRANSLATIONS_DIR = PROJECT_ROOT / "translations"
GLOSSARY_JSON = TRANSLATIONS_DIR / "glossary.json"

FONTS_DIR = PROJECT_ROOT / "fonts"
THAI_FONT = FONTS_DIR / "Kanit-Medium.ttf"
THAI_FONT_LICENSE = FONTS_DIR / "OFL-Kanit.txt"

PLUGIN_PROJECT = PROJECT_ROOT / "plugin" / "XInvaderThai.csproj"
PLUGIN_DLL = PROJECT_ROOT / "plugin" / "bin" / "Release" / "net472" / "XInvaderThai.dll"
LOADER_DLL = PROJECT_ROOT / "loader" / "bin" / "Release" / "net472" / "XInvaderThai.Loader.dll"
DOORSTOP_DIR = PROJECT_ROOT / "vendor" / "doorstop"  # Unity Doorstop 4.4.0 (winhttp.dll proxy), unmodified
# Mono.Cecil 0.10.4 with its one StrongNameKeyPair.PublicKey call replaced (the game's stripped mscorlib
# lacks it): tools/cecilcheck/bin/Release/net48/cecilcheck.exe fix vendor/Mono.Cecil.dll vendor/Mono.Cecil.game.dll
GAME_CECIL = PROJECT_ROOT / "vendor" / "Mono.Cecil.game.dll"

DIST_DIR = PROJECT_ROOT / "dist"
MOD_DIR = DIST_DIR / "mod"
