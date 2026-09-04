"""
Build the LangChain agent.

An "agent" = an LLM (the brain) + a set of tools (the hands).
The LLM reads the user's question, decides which tool to call,
reads the tool's result, and repeats until it can answer.

We use native tool calling: the model returns a structured tool call
that Ollama parses for us. This is far more reliable than the older
ReAct style, which asked the model to hand-write "Action:/Action Input:"
lines as plain text — small models get that format wrong constantly.
No API key required.
"""

import os

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_ollama import ChatOllama

from app.tools import get_tools


# The system prompt. With native tool calling we do NOT describe the
# tools or an output format here — Ollama sends the tool schemas to the
# model separately, so we only need to say when to reach for them.
SYSTEM_PROMPT = """You are a helpful assistant with access to tools.

Rules:
- Use a tool whenever the question needs one: any arithmetic, the current
  date or time, counting words or characters, transforming text, or picking
  a random number.
- Never guess the answer to those — call the tool and use its result.
- Pass real values as the tool arguments, never the argument names or types.
- After the tool replies, answer the user in one short, plain sentence.
- For simple chit-chat that needs no tool, just answer directly."""


def build_agent() -> AgentExecutor:
    """Create and return the ready-to-use agent."""
    # The LLM. Settings come from environment variables so we can
    # change them in Docker without editing code.
    llm = ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0,  # 0 = focused and predictable, good for tool use
    )

    tools = get_tools()

    # If the model calls a tool with badly shaped arguments, hand the error
    # back to it as text so it can retry, instead of crashing the request.
    for t in tools:
        t.handle_tool_error = True
        t.handle_validation_error = True

    # {agent_scratchpad} is where LangChain replays the tool calls and their
    # results on each loop, so the model can see what it already tried.
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,        # print the agent's thinking to the logs
        max_iterations=5,    # stop after 5 tool calls (safety limit)
    )
