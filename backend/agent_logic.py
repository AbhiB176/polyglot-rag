"""
Agentic routing + POML-to-LangChain bridge + Self-Refine loop.

This module wires together:
  1. POML templates (answer / critique / refine)
  2. OpenRouter-backed ChatOpenAI
  3. ChromaDB tool functions (one per language collection)
  4. A LangGraph ReAct agent for autonomous tool selection
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
# from poml.integration.langchain import LangchainPomlTemplate
from backend.poml_patch import LangchainPomlTemplatePatched as LangchainPomlTemplate

from backend import vector_store

load_dotenv()

# ── Path helpers ──────────────────────────────────────────────────────────────
_PROMPTS_DIR = Path(__file__).parent / "prompts"

# ── OpenRouter LLM ────────────────────────────────────────────────────────────
llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY", ""),
    model="anthropic/claude-3.5-sonnet",
    temperature=0.2,
)

# ══════════════════════════════════════════════════════════════════════════════
# POML-to-LangChain Bridge
# ══════════════════════════════════════════════════════════════════════════════
answer_template = LangchainPomlTemplate.from_file(str(_PROMPTS_DIR / "answer.poml"))
critique_template = LangchainPomlTemplate.from_file(str(_PROMPTS_DIR / "critique.poml"))
refine_template = LangchainPomlTemplate.from_file(str(_PROMPTS_DIR / "refine.poml"))

# LCEL chains: prompt | llm
answer_chain = answer_template | llm
critique_chain = critique_template | llm
refine_chain = refine_template | llm


# ══════════════════════════════════════════════════════════════════════════════
# Self-Refine Loop
# ══════════════════════════════════════════════════════════════════════════════
def _self_refine(query: str, language: str, context_chunks: str) -> str:
    """
    Three-step self-refine:
      1. Draft   — generate initial answer from context
      2. Critique — check draft against source docs for hallucinations
      3. Refine  — produce final answer incorporating critique
    """
    # Step 1: Draft
    draft_result = answer_chain.invoke(
        {"query": query, "language": language, "context_chunks": context_chunks}
    )
    draft_answer = draft_result.content

    # Step 2: Critique
    critique_result = critique_chain.invoke(
        {"draft_answer": draft_answer, "context_chunks": context_chunks}
    )
    critique = critique_result.content

    # If the critique says PASS, skip refinement
    if "PASS" in critique and "NEEDS_REVISION" not in critique:
        return draft_answer

    # Step 3: Refine
    refine_result = refine_chain.invoke(
        {
            "draft_answer": draft_answer,
            "critique": critique,
            "context_chunks": context_chunks,
        }
    )
    return refine_result.content


# ══════════════════════════════════════════════════════════════════════════════
# LangChain Tools — one per documentation collection
# ══════════════════════════════════════════════════════════════════════════════
def _format_chunks(docs: list[dict]) -> str:
    """Format retrieved chunks into a single string for injection into POML."""
    if not docs:
        return "(No documentation found for this query.)"
    parts = []
    for i, d in enumerate(docs, 1):
        source = d.get("metadata", {}).get("source", "unknown")
        parts.append(f"[{i}] (source: {source})\n{d['document']}")
    return "\n\n".join(parts)


@tool
def search_python_docs(query: str) -> str:
    """Search the Python documentation collection and return a refined answer.

    Use this tool when the user's question is about Python — for example,
    Python standard library, syntax, asyncio, type hints, pip, etc.
    """
    docs = vector_store.search("python_docs", query)
    context = _format_chunks(docs)
    return _self_refine(query, "Python", context)


@tool
def search_java_docs(query: str) -> str:
    """Search the Java documentation collection and return a refined answer.

    Use this tool when the user's question is about Java — for example,
    JDK classes, Spring, Maven, Gradle, JVM internals, etc.
    """
    docs = vector_store.search("java_docs", query)
    context = _format_chunks(docs)
    return _self_refine(query, "Java", context)


@tool
def search_js_docs(query: str) -> str:
    """Search the JavaScript documentation collection and return a refined answer.

    Use this tool when the user's question is about JavaScript or TypeScript —
    for example, Node.js, React, DOM APIs, npm, ES modules, etc.
    """
    docs = vector_store.search("js_docs", query)
    context = _format_chunks(docs)
    return _self_refine(query, "JavaScript", context)


# ══════════════════════════════════════════════════════════════════════════════
# Agent (LangGraph ReAct)
# ══════════════════════════════════════════════════════════════════════════════
_TOOLS = [search_python_docs, search_java_docs, search_js_docs]

agent = create_react_agent(model=llm, tools=_TOOLS)


async def run_agent_stream(query: str):
    """
    Stream events from the agent for UI progress updates.
    Yields dicts with 'type' and 'content'.
    """
    final_output = None
    
    # Use multi-mode streaming to capture both events (progress) and values (final state)
    async for chunk in agent.astream(
        {"messages": [HumanMessage(content=query)]},
        stream_mode=["events", "values"],
    ):
        mode, data = chunk
        print(f"DEBUG: Chunk mode={mode}")
        
        if mode == "events":
            event = data
            kind = event.get("event")
            name = event.get("name")
            print(f"DEBUG: Event kind={kind} name={name}")
            
            if kind == "on_tool_start":
                yield {
                    "type": "status", 
                    "content": f"Running tool: {name}..."
                }
            
            elif kind == "on_tool_end":
                # We can inspect data['data'].get('output') if we want to show brief results
                output = data["data"].get("output")
                if output:
                    # Truncate output for display if it's too long
                    preview = str(output)[:100] + "..." if len(str(output)) > 100 else str(output)
                    yield {
                        "type": "status",
                        "content": f"Tool '{name}' finished. Result: {preview}"
                    }
            
            elif kind == "on_retriever_end":
                 output = data["data"].get("output")
                 if output and isinstance(output, list):
                     yield {
                         "type": "status",
                         "content": f"Retrieved {len(output)} relevant documents."
                     }
                
        elif mode == "values":
            # Keep track of the latest state
            # The last value emitted by the stream is the final state
            if "messages" in data:
                ai_messages = [m for m in data["messages"] if hasattr(m, "content") and m.type == "ai"]
                if ai_messages:
                    final_output = ai_messages[-1].content

    if final_output:
        yield {"type": "answer", "content": final_output}
    else:
        yield {"type": "answer", "content": "Sorry, I could not generate an answer."}
