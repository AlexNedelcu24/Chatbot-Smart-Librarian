from typing import List, Dict, Any, Optional
from openai import OpenAI

class OpenAIChatClient:
    """Tiny wrapper around OpenAI Chat Completions with tool-calling support."""
    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is missing. Please export it in your shell.")
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = "auto",
    ):
        """Calls chat.completions with optional tool schemas."""
        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.4,
        }
        if tools:
            kwargs["tools"] = tools
            if tool_choice is not None:
                kwargs["tool_choice"] = tool_choice

        return self.client.chat.completions.create(**kwargs)
