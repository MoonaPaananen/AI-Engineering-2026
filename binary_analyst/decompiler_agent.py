from google.adk.agents import LlmAgent
from conf import api_model
import json

from shared_tools import check_path, open_binary, resolve_function, truncate

def _prepare(path: str, function: str):
    """Open the binary and resolve the function name. Returns (r2, name, error)."""
    if (err := check_path(path)):
        return None, None, err
    r2 = open_binary(path)
    resolved = resolve_function(r2, function)
    if resolved is None:
        return None, None, {
            "status": "error",
            "message": f"Function not found: {function}. Use list_functions to see valid names.",
        }
    return r2, resolved, None

def decompile_function(path: str, function: str) -> dict:
    """Decompile one function of a binary into C-like pseudocode.

    Args:
        path: Path to the binary file.
        function: Function name (e.g. 'main', 'check_password', 'fcn.140001506')
            or address (e.g. '0x140001506').

    Returns:
        A dict with status, the decompiler used and the pseudocode.
    """
    r2, name, err = _prepare(path, function)
    if err:
        return err

    # Prefer the r2ghidra decompiler (pdg) if installed, fall back to r2's own (pdc)
    code = r2.cmd(f"pdg @ {name}")
    decompiler = "r2ghidra"
    if not code.strip() or "r2pm" in code or "Cannot find" in code or "Invalid" in code:
        code = r2.cmd(f"pdc @ {name}")
        decompiler = "pdc"

    return {"status": "ok", "function": name, "decompiler": decompiler,
            "pseudocode": truncate(code)}

def disassemble_function(path: str, function: str) -> dict:
    """Disassemble one function of a binary into assembly.

    Use this when the pseudocode is unclear.

    Args:
        path: Path to the binary file.
        function: Function name or address.

    Returns:
        A dict with status and the assembly listing.
    """
    r2, name, err = _prepare(path, function)
    if err:
        return err
    return {"status": "ok", "function": name, "assembly": truncate(r2.cmd(f"pdf @ {name}"))}

def get_xrefs(path: str, function: str) -> dict:
    """List which functions call this function and which functions it calls.

    Args:
        path: Path to the binary file.
        function: Function name or address.

    Returns:
        A dict with 'called_by' and 'calls' lists.
    """
    r2, name, err = _prepare(path, function)
    if err:
        return err

    # Callers: references to this function
    callers = r2.cmdj(f"axtj @ {name}") or []
    called_by = sorted({c.get("fcn_name", hex(c.get("from", 0))) for c in callers})

    # Callees: call instructions inside this function
    ops = (r2.cmdj(f"pdfj @ {name}") or {}).get("ops", [])
    calls = sorted({op["disasm"] for op in ops if op.get("type") == "call"})

    return {"status": "ok", "function": name, "called_by": called_by, "calls": calls}

decompiler_agent = LlmAgent(
    name="DecompilerAgent",
    model=api_model,
    description=(
        "Decompiles and explains ONE function of a binary. "
        "Input: the binary path and the function name or address."
    ),
    instruction="""You are a reverse engineer analyzing one function at a time.

Steps:
1. Call decompile_function for the requested function.
2. If the pseudocode is unclear or looks wrong, call disassemble_function.
3. Call get_xrefs to see who calls this function and what it calls.

Then answer with exactly these sections:
- Function: the radare2 name
- Suggested name: a meaningful name (e.g. validate_password)
- Purpose: what the function does, in 1-3 sentences
- Logic: the key steps (comparisons, loops, decoding, calls)
- Security issues: e.g. unsafe strcpy without bounds check, hardcoded secret,
  weak XOR encoding. Write 'None found' if there are none.
- Recovered data: any secrets, keys or decoded values you can derive

Rules:
- Only report what you saw in the tool output. Do not guess.
- If you decode something (e.g. XOR), show the key and the bytes you used.
""",
    tools=[decompile_function, disassemble_function, get_xrefs],
)
