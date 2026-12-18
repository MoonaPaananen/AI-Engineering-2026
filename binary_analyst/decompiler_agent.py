from google.adk.agents import LlmAgent
from conf import api_model
from shared_tools import check_path, open_binary, resolve_function, truncate

def read_bytes(path: str, address: str, length: int) -> dict:
    """Read raw bytes from an address in the binary.

    Args:
        path: Path to the binary file.
        address: Start address, e.g. '0x140009000'.
        length: Number of bytes to read (max 256).
    """
    if (err := check_path(path)):
        return err
    data = open_binary(path).cmdj(f"pxj {min(length, 256)} @ {address}") or []
    return {"status": "ok", "address": address, "bytes": [hex(b) for b in data]}

def _open_function(path: str, function: str):
    """Open the binary and find the function. Returns (r2, name) or an error dict."""
    if (err := check_path(path)):
        return err
    r2 = open_binary(path)
    name = resolve_function(r2, function)
    if name is None:
        return {"status": "error", "message": f"Function not found: {function}"}
    return r2, name

def decompile_function(path: str, function: str) -> dict:
    """Decompile one function of a binary into C-like pseudocode.

    Args:
        path: Path to the binary file.
        function: Function name or address as listed by the triage.
    """
    result = _open_function(path, function)
    if isinstance(result, dict):
        return result
    r2, name = result
    return {"status": "ok", "function": name, "pseudocode": truncate(r2.cmd(f"pdc @ {name}"))}

def disassemble_function(path: str, function: str) -> dict:
    """Disassemble one function of a binary into assembly.

    Args:
        path: Path to the binary file.
        function: Function name or address as listed by the triage.
    """
    result = _open_function(path, function)
    if isinstance(result, dict):
        return result
    r2, name = result
    return {"status": "ok", "function": name, "assembly": truncate(r2.cmd(f"pdf @ {name}"))}

def get_xrefs(path: str, function: str) -> dict:
    """List which functions call this function and which functions it calls.

    Args:
        path: Path to the binary file.
        function: Function name or address as listed by the triage.
    """
    result = _open_function(path, function)
    if isinstance(result, dict):
        return result
    r2, name = result
    callers = r2.cmdj(f"axtj @ {name}") or []
    called_by = sorted({c.get("fcn_name", "unknown") for c in callers})
    ops = (r2.cmdj(f"pdfj @ {name}") or {}).get("ops", [])
    calls = sorted({op["disasm"] for op in ops if op.get("type") == "call"})

    return {"status": "ok", "function": name, "called_by": called_by, "calls": calls}

decompiler_agent = LlmAgent(
    name="DecompilerAgent",
    model=api_model,
    description="Decompiles and explains one function of a binary. "
                "Input: the binary path and the function name or address.",
    instruction="""You analyze one function of a binary.

Use decompile_function first. Use disassemble_function if the pseudocode is unclear.
Use get_xrefs to see how the function connects to the rest of the program.
If the function uses data stored in the binary, read it with read_bytes.

Answer with these sections:
- Function: the name you analyzed
- Suggested name: a descriptive name for the function
- Purpose: what the function does, in 1-3 sentences
- Logic: the key steps
- Security issues: any weaknesses you found, or 'None found'
- Recovered data: any secrets, keys or values you found, or 'None'

Only report what you saw in the tool output. Do not guess.
""",
    tools=[decompile_function, disassemble_function, get_xrefs, read_bytes],
)
