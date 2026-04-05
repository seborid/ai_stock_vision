import time
from openai import OpenAI

GATEWAY_URL = "http://192.168.1.105:18789/v1"
GATEWAY_TOKEN = "seborid"
DEFAULT_MODEL = "openclaw/default"


class OpenClawClient:
    def __init__(self, gateway_url=GATEWAY_URL, gateway_token=GATEWAY_TOKEN,
                 model=DEFAULT_MODEL):
        self.client = OpenAI(api_key=gateway_token, base_url=gateway_url)
        self.model = model
        self.session_id = "gui-chat-session"

    def chat_stream(self, user_message: str):
        """Yield text chunks from the streaming API response."""
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": user_message}],
            user=self.session_id,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def clear_session(self):
        """Reset session ID to clear conversation history."""
        self.session_id = f"gui-chat-{int(time.time())}"
