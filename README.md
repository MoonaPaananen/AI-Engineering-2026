# Multi-Agent System for Binary Reverse Engineering Using Google ADK

The system analyzes a compiled binary without its source code. It finds out what the
program does, recovers secrets and reports security issues.

## Multi-agent structure

The system uses the **Supervisor** orchestration pattern. The lead agent calls the other
agents as tools (`AgentTool`), receives their answers and decides the next step.

| Agent | Role | Tools |
|---|---|---|
| **LeadAnalyst** (root agent) | Plans the analysis, calls the other agents and decides how many functions to decompile | TriageAgent, DecompilerAgent, ReportWriter |
| **TriageAgent** | Takes a quick first look at the binary without decompiling it and suggests which functions to analyze | `get_file_info`, `get_imports`, `get_strings`, `list_functions`, `find_string_references` |
| **DecompilerAgent** | Decompiles and explains one function at a time and returns a written summary to the lead | `decompile_function`, `disassemble_function`, `get_xrefs` |
| **ReportWriter** | Writes the final report from the findings and saves it to `reports/` | `save_report` |

The tools use [radare2](https://github.com/radareorg/radare2) through `r2pipe`.

## Test binaries

The test programs are compiled with gcc (MinGW-w64) and stored in `compiled_files/`:

- `game.c`: a simple number guessing game
- `test_code.c`: contains a stack buffer overflow, a hardcoded password and an
  XOR-encoded flag

Each program is compiled at three difficulty levels:

| Level | Command | Description |
|---|---|---|
| Easy | `gcc -O0 -fno-stack-protector -o` | Function names and symbols are kept |
| Medium | `gcc -O0 -fno-stack-protector -s -o` | Symbols are removed, so functions must be identified from their code and the strings they use |
| Hard | `gcc -O2 -fno-stack-protector -s -o` | Symbols are removed and optimization is enabled, so the code structure no longer matches the source |

## Requirements

- Python 3.11 or newer
- Access to Lehmus AI: University of Oulu network or VPN

## Installation

1. Create a virtual environment and install the Python packages:

   ```
   python -m venv .venv
   .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Install radare2:
   - **Windows:** downloaded automatically on the first run. Alternatively run
     `powershell -ExecutionPolicy Bypass -File setup_radare2.ps1`.
   - **Linux:** `sudo apt install radare2`
   - **macOS:** `brew install radare2`

3. Copy `.env.example` to `.env` and fill in your Lehmus API key.

## Usage

```
python main.py compiled_files/game_easy.exe
```

The agents' progress is printed to the console and the final report is saved to `reports/`.