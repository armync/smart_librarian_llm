# app/llm_orchestrator.py
import os
import json
from typing import Dict, List, cast

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
    ChatCompletionToolParam,
)

from rag.retriever import search
from app.tools import get_summary_by_title

load_dotenv()

CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini")

client = OpenAI()

tool_schema: List[ChatCompletionToolParam] = cast(List[ChatCompletionToolParam], [
    {
        "type": "function",
        "function": {
            "name": "get_summary_by_title",
            "description": "Return the complete summary (long form) for an exact book title.",
            "parameters": {
                "type": "object",
                "properties": {"title": {"type": "string"}},
                "required": ["title"],
            },
        },
    }
])

SYSTEM_PROMPT = (
    "You are Smart Librarian. Recommend exactly one book based on the user's intent. "
    "Explain briefly why. Then call the tool to return the complete summary for the selected title."
)

def build_context(q: str, k: int = 3) -> str:
    """Builds textual context from the top-k RAG hits for the LLM."""
    hits = search(q, k=k)
    lines: List[str] = []
    for h in hits:
        md = h["metadata"]

        themes = md.get("themes", "")
        short = md.get("short_summary", "")
        title = md.get("title", "")
        lines.append(f"- {title} | {themes} | {short}")
    return "\n".join(lines)

def chat_with_tool(user_query: str) -> Dict[str, str]:
    """Main entry: calls OpenAI Chat Completions with tools; on tool-call, returns the long summary."""
    ctx = build_context(user_query)

    messages: List[ChatCompletionMessageParam] = [
        ChatCompletionSystemMessageParam(role="system", content=SYSTEM_PROMPT),
        ChatCompletionUserMessageParam(role="user", content=user_query),
        ChatCompletionSystemMessageParam(role="system", content="Context RAG:\n" + ctx),
    ]

    print(">> Sending to GPT model:", CHAT_MODEL)
    print(">> Messages:", messages)

    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        tools=tool_schema,
        tool_choice="auto",
    )

    msg = resp.choices[0].message
    assistant_text = msg.content or ""
    title = ""
    summary = ""

    if msg.tool_calls:
        for call in msg.tool_calls:
            if call.function.name == "get_summary_by_title":
                args = json.loads(call.function.arguments or "{}")
                title = args.get("title", "")
                summary = get_summary_by_title(title)

    return {
        "assistant_reply": assistant_text.strip(),
        "recommended_title": title,
        "full_summary": summary.strip(),
    }
