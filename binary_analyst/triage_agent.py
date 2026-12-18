import hashlib

from google.adk.agents import LlmAgent

from conf import api_model
from shared_tools import check_path, open_binary

MAX_STRINGS = 200
MIN_STRING_LENGTH = 4
RUNTIME_PREFIXES = ("dbg.", "sym.__", "sym._", "sym.imp.", "entry")
RUNTIME_NAMES = {"sym.printf"}

def _is_runtime_function(f: dict) -> bool:
    name = f.get("name", "")
    small = f.get("size", 0) <= 8
    return name.startswith(RUNTIME_PREFIXES) or name in RUNTIME_NAMES or small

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
        "stripped": bin_info.get("stripped"),
        "sha256": sha256,
    }

def get_strings(path: str) -> dict:
    """Return readable strings from a binary.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    strings = open_binary(path).cmdj("izj") or []
    result = [s["string"] for s in strings if len(s.get("string", "")) >= MIN_STRING_LENGTH]
    return {"status": "ok", "count": len(result), "strings": result[:MAX_STRINGS]}

def get_imports(path: str) -> dict:
    """Return the library functions the binary imports.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    imports = open_binary(path).cmdj("iij") or []
    names = sorted({i["name"] for i in imports if i.get("name")})
    return {"status": "ok", "imports": names}

def list_functions(path: str) -> dict:
    """List the functions of a binary, without compiler runtime functions.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    functions = open_binary(path).cmdj("aflj") or []
    result = [
        {"name": f["name"], "size": f.get("size")}
        for f in functions
        if not _is_runtime_function(f)
    ]
    return {"status": "ok", "count": len(result), "functions": result}

def find_string_references(path: str) -> dict:
    """List which functions use each readable string of a binary.

    Args:
        path: Path to the binary file.
    """
    if (err := check_path(path)):
        return err
    r2 = open_binary(path)
    references = []
    for s in (r2.cmdj("izj") or [])[:MAX_STRINGS]:
        if len(s.get("string", "")) < MIN_STRING_LENGTH:
            continue
        refs = r2.cmdj(f"axtj @ {s['vaddr']}") or []
        users = sorted({r["fcn_name"] for r in refs if r.get("fcn_name")})
        if users:
            references.append({"string": s["string"], "used_by": users})
    return {"status": "ok", "references": references}

triage_agent = LlmAgent(
    name="TriageAgent",
    model=api_model,
    description="Takes a quick first look at a binary without decompiling it. "
                "Input: the binary path.",
    instruction="""You do a quick first look at a binary. You do not decompile code.

Use all your tools: get_file_info, get_imports, get_strings, list_functions
and find_string_references.

Answer with these sections:
- File: format, architecture, bits, stripped yes/no
- Notable imports: imports that hint at what the program does or at risks
- Notable strings: strings that reveal behavior, and strings that look encoded
- Program functions: functions that belong to the program itself, found from
  list_functions and from which functions use the program's strings
- Priorities: the functions to decompile next, most important first,
  each with a one-line reason

Rules:
- Skip compiler runtime functions. They usually use no program strings.
- If no function uses program strings, suggest starting from main.
- Only report what you saw in the tool output.
- Keep the answer short. It is input for the lead analyst, not the final report.
""",
    tools=[get_file_info, get_imports, get_strings, list_functions, find_string_references],
)
