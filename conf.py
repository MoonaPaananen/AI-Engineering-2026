import os
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv
load_dotenv()

MAX_CHARS = 6000
R2_DIR = "radare2_tool"
R2_RELEASE_API = "https://api.github.com/repos/radareorg/radare2/releases/latest"

api_model = LiteLlm(
    model=os.environ["LEHMUS_MODEL_ID"],
    api_base=os.environ["LEHMUS_API_URL"],
    api_key=os.environ["LEHMUS_API_KEY"],
)
