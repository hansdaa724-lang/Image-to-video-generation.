
from huggingface_hub import InferenceClient

from config import HF_TOKEN, VIDEO_MODEL

client = InferenceClient(
    provider="auto",
    api_key=HF_TOKEN
)


def generate_video(prompt):

    video = client.text_to_video(
        prompt=prompt,
        model=VIDEO_MODEL
    )

    if not video:
        raise RuntimeError("Video generation returned empty data")

    return bytes(video)
