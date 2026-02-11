"""
Monkey-patch for POML on Windows.
The official `poml` package uses `tempfile.NamedTemporaryFile` which keeps the file open.
On Windows, opened files cannot be read by other processes (Node.js).
This patch provides a `poml_patched` function that closes temp files before calling Node.
"""

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# We need the path to the installed CLI script
import poml.cli

CLI_SCRIPT = os.path.join(os.path.dirname(poml.cli.__file__), "js", "cli.js")


def _run_node_command(args: List[str]) -> subprocess.CompletedProcess:
    """Run a Node.js command using the system node binary."""
    # We rely on system 'node' being in PATH, which we verified.
    # This avoids dependency on internal APIs of nodejs_wheel.
    cmd = ["node"] + args
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def poml_patched(
    markup: str | Path,
    context: dict | str | Path | None = None,
    chat: bool = True,
) -> Any:
    """
    Windows-safe POML processor.
    Writes context to a closed temp file before calling Node.js.
    """
    temp_files = []
    try:
        # 1. Handle Markup
        if isinstance(markup, Path):
            markup_path = str(markup.resolve())
        elif os.path.exists(str(markup)):
            markup_path = os.path.abspath(str(markup))
        else:
            # It's a string, write to temp file
            t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".poml", encoding="utf-8")
            t.write(markup)
            t.close()
            temp_files.append(t.name)
            markup_path = os.path.abspath(t.name)

        # 2. Handle Context
        context_path = None
        if context:
            if isinstance(context, (dict, list)):
                t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".json", encoding="utf-8")
                json.dump(context, t)
                t.close()
                temp_files.append(t.name)
                context_path = os.path.abspath(t.name)
            elif os.path.exists(str(context)):
                context_path = os.path.abspath(str(context))

        # 3. Handle Output file
        output_t = tempfile.NamedTemporaryFile("w", delete=False, suffix=".json", encoding="utf-8")
        output_t.close()
        temp_files.append(output_t.name)
        output_path = os.path.abspath(output_t.name)

        # 4. Construct Command
        args = [CLI_SCRIPT, "-f", markup_path, "-o", output_path]
        if context_path:
            args.extend(["--context-file", context_path])
        
        args.extend(["--chat", "true" if chat else "false"])

        # 5. Run Node.js
        proc = _run_node_command(args)
        
        if proc.returncode != 0:
            raise RuntimeError(f"POML command failed ({proc.returncode}):\n{proc.stderr}")

        # 6. Read Output
        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
             # If output empty, try stdout? CLI usually writes to file.
             return proc.stdout or []
             
        with open(output_path, "r", encoding="utf-8") as f:
            result = json.load(f)

        # 7. Format Result (Legacy "message_dict" compatible)
        if isinstance(result, dict) and "messages" in result:
             return result["messages"]
        return result

    finally:
        # Cleanup temp files
        for p in temp_files:
            try:
                if os.path.exists(p):
                    os.unlink(p)
            except OSError:
                pass


# ── LangChain Template Implementation using Patched function ─────────────
from langchain_core.prompt_values import ChatPromptValue, StringPromptValue
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from pydantic import Field

def _convert_to_langchain_messages(poml_messages: list) -> List[BaseMessage]:
    """Convert JSON POML messages to LangChain message objects."""
    lc_messages = []
    for msg in poml_messages:
        role = msg.get("speaker")
        if not role: 
             # fallback for legacy format
             role = msg.get("role")
             
        content = msg.get("content")
        # Handle rich content if needed (text only for now)
        if isinstance(content, list):
             text_parts = []
             for p in content:
                 if isinstance(p, str):
                     text_parts.append(p)
                 elif isinstance(p, dict) and "text" in p:
                     text_parts.append(p["text"])
                 else:
                     text_parts.append(str(p))
             content = "".join(text_parts)

        if role == "human" or role == "user":
            lc_messages.append(HumanMessage(content=content))
        elif role == "ai" or role == "assistant":
            lc_messages.append(AIMessage(content=content))
        elif role == "system":
            lc_messages.append(SystemMessage(content=content))
        elif role == "tool":
            lc_messages.append(ToolMessage(content=content, tool_call_id="unknown"))
        else:
            lc_messages.append(HumanMessage(content=content))
    return lc_messages


class LangchainPomlTemplatePatched(PromptTemplate):
    """
    Patched compatibility layer for POML templates on Windows.
    """
    template_file: Union[str, Path, None] = Field(default=None)
    speaker_mode: bool = Field(default=True)
    
    @classmethod
    def from_file(cls, template_file: str | Path, **kwargs):
        # Create instance with empty defaults, then set file
        instance = cls(input_variables=[], template="") 
        instance.template_file = template_file
        return instance

    def format(self, **kwargs) -> Union[ChatPromptValue, StringPromptValue]:
        # Logic copied from official SDK but using poml_patched
        markup = self.template_file
        messages = poml_patched(markup, context=kwargs, chat=self.speaker_mode)
        
        # Convert to relevant LangChain types
        if self.speaker_mode:
            lc_messages = _convert_to_langchain_messages(messages)
            return ChatPromptValue(messages=lc_messages)
        else:
             if isinstance(messages, list) and len(messages) > 0:
                 return StringPromptValue(text=str(messages[0].get("content", "")))
             return StringPromptValue(text=str(messages))
    
    def invoke(self, input: Dict, config: Optional[Any] = None, **kwargs) -> Union[ChatPromptValue, StringPromptValue]:
        return self.format(**input)
