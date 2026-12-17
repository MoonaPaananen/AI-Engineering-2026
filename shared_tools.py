from functools import lru_cache
from pathlib import Path
import r2pipe

MAX_CHARS = 6000

@lru_cache(maxsize=8)
def open_binary(path: str):
    """Open a binary in radare2 once and run the analysis (cached per path)."""
    r2 = r2pipe.open(path, flags=["-2"])
    r2.cmd("aaa")
    return r2

def check_path(path: str) -> dict | None:
    if not Path(path).is_file():
        return {"status": "error", "message": f"File not found: {path}"}
    return None

def truncate(text: str) -> str:
    if len(text) <= MAX_CHARS:
        return text
    return text[:MAX_CHARS] + "\n... [truncated]"

def resolve_function(r2, function: str) -> str | None:
    """Find the radare2 name for a function, e.g. 'main' -> 'sym.main'."""
    for name in [function, f"sym.{function}", f"sym._{function}", f"fcn.{function}"]:
        if r2.cmd(f"afi @ {name}").strip():
            return name
    return None
