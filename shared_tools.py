import json
import os
import shutil
import sys
import urllib.request
import zipfile
from functools import lru_cache
from pathlib import Path
import r2pipe
from conf import MAX_CHARS, R2_DIR, R2_RELEASE_API

PROJECT_ROOT = Path(__file__).resolve().parent
TOOLS_DIR = PROJECT_ROOT / R2_DIR

def _find_radare2(base: Path) -> Path | None:
    """Return the path of radare2.exe under base, or None."""
    if not base.exists():
        return None
    for exe in [base / "radare2.exe", *base.rglob("radare2.exe")]:
        if exe.is_file():
            return exe
    return None

def _add_to_path(folder: Path) -> None:
    os.environ["PATH"] = str(folder) + os.pathsep + os.environ["PATH"]

def _download_radare2() -> None:
    """Download the official radare2 Windows build from GitHub into TOOLS_DIR."""
    print(f"radare2 not found. Downloading the Windows build into {TOOLS_DIR} (first run only)...")
    request = urllib.request.Request(R2_RELEASE_API, headers={"User-Agent": "binary-analyst"})
    with urllib.request.urlopen(request) as response:
        release = json.load(response)

    names = [a["name"] for a in release["assets"]]
    assets = [
        a for a in release["assets"]
        if a["name"].startswith("radare2-") and a["name"].endswith("w64.zip")
        and "blob" not in a["name"]
    ]
    if not assets:
        raise RuntimeError(f"No suitable radare2 Windows build found. Assets: {names}")

    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = TOOLS_DIR / "radare2.zip"
    urllib.request.urlretrieve(assets[0]["browser_download_url"], zip_path)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(TOOLS_DIR)
    zip_path.unlink()
    print(f"Downloaded {assets[0]['name']}")

def ensure_radare2() -> None:
    """Make sure radare2 can be found: PATH, R2_BIN, TOOLS_DIR, or download it (Windows)."""
    if shutil.which("radare2"):
        return

    search_dirs = [TOOLS_DIR]
    if os.environ.get("R2_BIN"):
        search_dirs.insert(0, Path(os.environ["R2_BIN"]))
    for base in search_dirs:
        if (exe := _find_radare2(base)):
            _add_to_path(exe.parent)
            return

    if sys.platform == "win32":
        _download_radare2()
        if (exe := _find_radare2(TOOLS_DIR)):
            _add_to_path(exe.parent)
            return

    raise RuntimeError(
        "radare2 not found. Linux: sudo apt install radare2, macOS: brew install radare2"
    )

@lru_cache(maxsize=8)
def open_binary(path: str):
    """Open a binary in radare2 once and run the analysis (cached per path)."""
    ensure_radare2()
    r2 = r2pipe.open(path, flags=["-2"])
    r2.cmd("aaa")
    return r2


def check_path(path: str) -> dict | None:
    """Return an error dict if the file does not exist, otherwise None."""
    if not Path(path).is_file():
        return {"status": "error", "message": f"File not found: {path}"}
    return None

def truncate(text: str) -> str:
    """Limit text to MAX_CHARS characters."""
    if len(text) <= MAX_CHARS:
        return text
    return text[:MAX_CHARS] + "\n... [truncated]"

def resolve_function(r2, function: str) -> str | None:
    """Find the radare2 name for a function, e.g. 'main' -> 'sym.main'."""
    for name in [function, f"sym.{function}", f"sym._{function}", f"fcn.{function}"]:
        if r2.cmd(f"afi @ {name}").strip():
            return name
    return None
