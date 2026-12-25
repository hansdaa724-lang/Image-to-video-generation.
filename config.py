
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")

ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

CHAT_MODEL = os.getenv(
    "HF_CHAT_MODEL",
    "meta-llama/Llama-3.1-8B-Instruct"
)

IMAGE_MODEL = os.getenv(
    "HF_IMAGE_MODEL",
    "black-forest-labs/FLUX.1-dev"
)

VIDEO_MODEL = os.getenv(
    "HF_VIDEO_MODEL",
    "Wan-AI/Wan2.2-TI2V-5B"
)
