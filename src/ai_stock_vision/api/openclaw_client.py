import time
import httpx
from openai import OpenAI

GATEWAY_URL = "https://frp-net.com:37886/v1"
GATEWAY_TOKEN = "seborid"
DEFAULT_MODEL = "openclaw/default"


class OpenClawClient:
    def __init__(self, gateway_url=GATEWAY_URL, gateway_token=GATEWAY_TOKEN,
                 model=DEFAULT_MODEL):
        http_client = httpx.Client(verify=False)  # Disable SSL verification for self-signed certs
        self.client = OpenAI(api_key=gateway_token, base_url=gateway_url, http_client=http_client)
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
