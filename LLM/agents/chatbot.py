from typing import List, Dict, Any, Optional, Tuple
from services.openai_client import OpenAIChatClient
from tools.summary_tool import get_summary_by_title, get_tool_schema
from rag.retriever import BookRetriever
import json
import base64
import io
import os
import tempfile

SYSTEM_PROMPT = (
    "You are BookBot, a helpful RAG-powered assistant that recommends exactly ONE book "
    "based on the user's interests. You must use the provided RAG context to ground your answer. "
    "Respond in English, conversationally, and briefly justify using the context.\n\n"
    "After you recommend a single exact English title (e.g., '1984'), you MUST call the tool "
    "get_summary_by_title with that exact title to fetch the full English summary, and then "
    "append it after your recommendation under a heading 'Full Summary'. "
    "Do not hallucinate titles. If no suitable title is found in the RAG context, ask a follow-up."
)

def _format_context(hits: List[Dict[str, Any]]) -> str:
    lines = []
    for h in hits:
        m = h["metadata"]
        lines.append(
            f"- Title: {m.get('title')} | Author: {m.get('author')} | "
            f"Themes: {m.get('themes')} | Summary: {h.get('summary')}"
        )
    return "\n".join(lines)

class BookChatbot:
    def __init__(self, llm: OpenAIChatClient, retriever: BookRetriever):
        self.llm = llm
        self.retriever = retriever
        self.tools = [get_tool_schema()]
        self.client = self.llm.client

    def _is_inappropriate(self, text: str) -> bool:
        try:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a strict content filter. "
                        "If the user text contains offensive, vulgar, or abusive language, answer ONLY 'yes'. "
                        "If it does not, answer ONLY 'no'."
                    ),
                },
                {"role": "user", "content": text},
            ]
            resp = self.client.chat.completions.create(
                model="gpt-4.1-nano",
                messages=messages,
                temperature=0,
                max_tokens=2,
            )
            answer = resp.choices[0].message.content.strip().lower()
            return answer == "yes"
        except Exception:
            return False

    def _maybe_infer_title(self, content: str, hits: List[Dict[str, Any]]) -> Optional[str]:
        titles = [h["metadata"].get("title") for h in hits if h.get("metadata")]
        for t in titles:
            if t and t in (content or ""):
                return t
        return titles[0] if titles else None

    def _generate_book_image(self, title: str, themes: Optional[str] = None) -> Optional[bytes]:
        """
        Generate an imagine (PNG bytes)
        """
        try:
            prompt = f"An artistic, detailed book cover illustration for '{title}'."
            if themes:
                prompt += f" Themes: {themes}."
            img = self.client.images.generate(
                model="gpt-image-1",
                prompt=prompt,
                size="1024x1024"  # suportat: 1024x1024, 1024x1536, 1536x1024, auto
            )
            b64 = img.data[0].b64_json
            return base64.b64decode(b64) if b64 else None
        except Exception as e:
            print("Image generation failed:", e)
            return None

    # --------------------------- Text-to-Speech (TTS) -------------------------
    def synthesize_speech(self, text: str, voice: str = "alloy") -> Optional[bytes]:
        """
        Conver text in audio (bytes) using OpenAI TTS.
        """
        import tempfile, os
        try:
            with self.client.audio.speech.with_streaming_response.create(
                    model="gpt-4o-mini-tts",
                    voice=voice,
                    input=text,
                    response_format="mp3"  # ✅ corect
            ) as response:
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                    tmp_path = tmp.name
                try:
                    response.stream_to_file(tmp_path)
                    with open(tmp_path, "rb") as f:
                        return f.read()
                finally:
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
        except Exception as e:
            print("TTS failed:", e)
            return None

    # -------------------------------------------------------------------------

    def ask(self, user_query: str, themes: Optional[List[str]] = None) -> Tuple[str, Optional[bytes]]:
        if self._is_inappropriate(user_query):
            return (
                "I’m happy to help with book recommendations, but I can’t proceed with "
                "messages that include offensive language. "
                "Please rephrase your request politely and I’ll suggest a title with a full summary. 🙏",
                None
            )

        hits = self.retriever.retrieve(query=user_query, themes=themes, top_k=3, fetch_k=15)
        if not hits:
            return (
                "I couldn't find anything relevant. Could you share more details (themes, period, favorite author)?",
                None,
            )

        context_blob = _format_context(hits)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
            {"role": "system", "content": f"RAG CONTEXT (top {len(hits)}):\n{context_blob}"},
        ]

        resp = self.llm.chat(messages=messages, tools=self.tools, tool_choice="auto")
        msg = resp.choices[0].message
        tool_calls = getattr(msg, "tool_calls", None)

        chosen_title = None
        full_summary = None

        if tool_calls:
            for tc in tool_calls:
                if tc.function.name == "get_summary_by_title":
                    args = tc.function.arguments
                    data = json.loads(args) if isinstance(args, str) else (args or {})
                    chosen_title = data.get("title", "") or chosen_title
                    full_summary = get_summary_by_title(chosen_title or "")
                    break
        else:
            chosen_title = self._maybe_infer_title(msg.content or "", hits)
            if chosen_title:
                full_summary = get_summary_by_title(chosen_title)

        if chosen_title and full_summary:
            rec_text = (msg.content or "").strip() or f'I recommend "{chosen_title}".'
            themes_str = hits[0]["metadata"].get("themes", "") if hits else None
            image_bytes = self._generate_book_image(chosen_title, themes_str)
            answer = f"""{rec_text}

**Full Summary — {chosen_title}:**
{full_summary}"""
            return answer, image_bytes

        return msg.content or "No content.", None
