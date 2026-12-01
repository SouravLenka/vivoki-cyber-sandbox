"""Optional reviewer interface. Rule scoring always remains authoritative."""
from typing import Protocol
class AIReviewer(Protocol):
    def review(self, message_key: str, body: str, audience: str) -> float: ...
class NoOpReviewer:
    def review(self, message_key: str, body: str, audience: str) -> float: return 0.0
class AnthropicReviewer(NoOpReviewer):
    """Conservative optional reviewer; returned contribution is capped at 30%."""
    def __init__(self, api_key: str): self.api_key=api_key
    def review(self, message_key: str, body: str, audience: str) -> float:
        try:
            import anthropic
            client=anthropic.Anthropic(api_key=self.api_key)
            response=client.messages.create(model="claude-3-5-haiku-latest",max_tokens=30,temperature=0,
              messages=[{"role":"user","content":f"Score this {audience} incident response from 0 to 100 for clarity, accuracy, empathy and professionalism. Return only a number. Message: {body}"}])
            return max(0,min(100,float(response.content[0].text.strip())))
        except Exception:
            return 0.0
