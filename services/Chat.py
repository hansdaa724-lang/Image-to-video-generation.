
from huggingface_hub import InferenceClient

from config import HF_TOKEN, CHAT_MODEL

client = InferenceClient(
    provider="auto",
    api_key=HF_TOKEN
)


def generate_chat(history):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful AI assistant. "
                "Answer clearly and accurately. "
                "Protect user privacy and maintain "
                "appropriate safety boundaries."
            )
        }
    ]

    messages.extend(history)

    result = client.chat_completion(
        messages=messages,
        model=CHAT_MODEL,
        max_tokens=500
    )

    answer = result.choices[0].message.content

    if not answer:
        raise RuntimeError("Empty AI response")

    return answer
