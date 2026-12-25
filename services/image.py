
import io

from huggingface_hub import InferenceClient

from config import HF_TOKEN, IMAGE_MODEL

client = InferenceClient(
    provider="auto",
    api_key=HF_TOKEN
)


def generate_image(prompt):

    image = client.text_to_image(
        prompt=prompt,
        model=IMAGE_MODEL
    )

    output = io.BytesIO()

    image.save(output, format="PNG")

    return output.getvalue()
