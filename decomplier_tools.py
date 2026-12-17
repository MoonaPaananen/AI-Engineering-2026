# triage_tools.py
import hashlib

from shared_tools import check_path, open_binary

# Compiler runtime functions that are not part of the program logic
RUNTIME_MARKERS = ("CRT", "__main", "__getmainargs", "imp.", "entry", "__mingw", "_pei386")
MAX_STRINGS = 200


def get_file_info(path: str) -> dict:
    """Return basic information about a binary: format, architecture, stripped, hash.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    info = open_binary(path).cmdj("ij")
    bin_info = info.get("bin", {})
    with open(path, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()
    return {
        "status": "ok",
        "format": info.get("core", {}).get("format"),
        "arch": bin_info.get("arch"),
        "bits": bin_info.get("bits"),
        "os": bin_info.get("os"),
        "stripped": bin_info.get("stripped"),
        "sha256": sha256,
    }

def get_strings(path: str) -> dict:
    """Return readable strings from the data sections of a binary.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    strings = open_binary(path).cmdj("izj") or []
    result = [
        {"address": hex(s["vaddr"]), "string": s["string"]}
        for s in strings
        if len(s.get("string", "")) >= 4  # skip very short noise
    ]
    return {"status": "ok", "count": len(result), "strings": result[:MAX_STRINGS]}


def get_imports(path: str) -> dict:
    """Return the library functions the binary imports (e.g. strcmp, strcpy).

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    imports = open_binary(path).cmdj("iij") or []
    names = sorted({i.get("name", "") for i in imports if i.get("name")})
    return {"status": "ok", "imports": names}


def list_functions(path: str) -> dict:
    """List user-defined functions with their radare2 names, addresses and sizes.

    Compiler runtime functions are filtered out.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    functions = open_binary(path).cmdj("aflj") or []
    result = [
        {
            "name": f["name"],
            "address": hex(f.get("addr", f.get("offset", 0))),
            "size": f.get("size"),
        }
        for f in functions
        if not any(marker in f["name"] for marker in RUNTIME_MARKERS)
    ]
    return {"status": "ok", "count": len(result), "functions": result}


if __name__ == "__main__":
    BINARY = "codes/crackme1_easy.exe"
    print(get_file_info(BINARY))
    print(get_imports(BINARY))
    print(list_functions(BINARY))
    for s in get_strings(BINARY)["strings"][:20]:
        print(s)
