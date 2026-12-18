


## Installation

1. Create a virtual environment and install the Python packages:
       python -m venv .venv
       .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
       pip install -r requirements.txt

2. Install radare2:
   - Windows:  powershell -ExecutionPolicy Bypass -File setup_radare2.ps1
   - Linux:    sudo apt install radare2

3. Run:
    python main.py codes/crackme1_easy.exe