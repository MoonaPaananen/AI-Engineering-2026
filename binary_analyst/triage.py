import hashlib
from google.adk.agents import LlmAgent
from conf import api_model
from shared_tools import check_path, open_binary

MAX_STRINGS = 200
MIN_STRING_LENGTH = 4
THUNK_MAX_SIZE = 8
RUNTIME_MARKERS = ("CRT", "__main", "__getmainargs", "imp.", "entry", "__mingw", "_pei386")
KNOWN_RUNTIME_NAMES = {"sym.printf", "sym.register_frame_ctor", "dbg.atexit"}

def _is_runtime_function(f: dict) -> bool:
    name = f.get("name", "")
    return (
        name.startswith("dbg.")                    # MinGW runtime with debug info
        or name.startswith(("sym.__", "sym._"))    # compiler helpers
        or name in KNOWN_RUNTIME_NAMES
        or f.get("size", 0) <= THUNK_MAX_SIZE      # import thunks (jmp to DLL)
        or any(marker in name for marker in RUNTIME_MARKERS)
    )

def get_file_info(path: str) -> dict:
    """Return basic information about a binary: format, architecture, stripped, hash.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    info = open_binary(path).cmdj("ij") or {}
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
        if len(s.get("string", "")) >= MIN_STRING_LENGTH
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
    names = sorted({i["name"] for i in imports if i.get("name")})
    return {"status": "ok", "count": len(names), "imports": names}

def list_functions(path: str) -> dict:
    """List user-defined functions with their radare2 names, addresses and sizes.

    Compiler runtime functions and import thunks are filtered out.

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
        if not _is_runtime_function(f)
    ]
    return {"status": "ok", "count": len(result), "functions": result}

triage_agent = LlmAgent(
    name="TriageAgent",
    model=api_model,
    description=(
        "Performs a fast first look at a binary without decompiling it: "
        "file info, strings, imports and user-defined functions. "
        "Input: the binary path."
    ),
    instruction="""You are a malware/binary triage analyst. You do NOT decompile code.
Your job is to get a quick overview and decide what deserves a closer look.

Steps:
1. Call get_file_info.
2. Call get_imports.
3. Call get_strings.
4. Call list_functions.

Then answer with exactly these sections:
- File: format, architecture, bits, stripped yes/no
- Notable imports: imports that hint at behavior, with a short reason
  (e.g. strcpy -> possible buffer overflow, strcmp -> comparison/password check,
  socket -> network activity)
- Notable strings: strings that reveal behavior (prompts, messages, passwords,
  URLs, paths) and any strings that look encoded or random
- Functions: the user-defined functions (name and address)
- Priorities: the functions the next analyst should decompile, ordered by
  importance, each with a one-line reason

Rules:
- Ignore compiler runtime functions (names with CRT, __main, mingw, dbg.).
- Only report what you saw in the tool output. Do not guess what code does.
- Keep the answer short: it is input for the lead analyst, not the final report.
""",
    tools=[get_file_info, get_imports, get_strings, list_functions],
)
