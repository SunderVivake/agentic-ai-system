"""
The 5 tools our agent can use.

None of these need an API key or an internet connection.
Each tool is just a normal Python function wrapped with @tool so
LangChain can hand it to the LLM.

The docstring and the argument names of each function are IMPORTANT:
the LLM reads them to decide when to call the tool and what to pass,
so keep them short, clear, and use one typed argument per real input.
"""

import ast
import operator
import random
from datetime import datetime

from langchain_core.tools import tool


# ---------------------------------------------------------------------------
# Tool 1: Calculator (safe — does NOT use Python's dangerous eval())
# ---------------------------------------------------------------------------

# Only these math operators are allowed. Anything else is rejected.
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,  # negative numbers, e.g. -5
}


def _safe_eval(node):
    """Walk the parsed math expression and compute it safely."""
    if isinstance(node, ast.Constant):  # a number like 3 or 4.5
        return node.value
    if isinstance(node, ast.BinOp):  # something like 2 + 3
        return _ALLOWED_OPERATORS[type(node.op)](
            _safe_eval(node.left), _safe_eval(node.right)
        )
    if isinstance(node, ast.UnaryOp):  # something like -7
        return _ALLOWED_OPERATORS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported expression")


@tool
def calculator(expression: str) -> str:
    """Do math. Pass a plain arithmetic expression such as '12 * (3 + 4)'.
    Supports + - * / ** % and parentheses. Use this for ANY calculation."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _safe_eval(tree.body)
        return str(result)
    except Exception:
        return f"Could not calculate '{expression}'. Use only numbers and + - * / ** % ()."


# ---------------------------------------------------------------------------
# Tool 2: Current date and time
# ---------------------------------------------------------------------------

@tool
def current_datetime() -> str:
    """Get the current date and time. Use this whenever you are asked what the
    day, date, month, year or time is. Takes no arguments."""
    return datetime.now().strftime("%A, %d %B %Y, %H:%M:%S")


# ---------------------------------------------------------------------------
# Tool 3: Text statistics (word and character count)
# ---------------------------------------------------------------------------

@tool
def text_stats(text: str) -> str:
    """Count the words and characters in a piece of text.
    Pass the text to analyse. Use this for 'how many words/letters' questions."""
    words = len(text.split())
    characters = len(text)
    return f"words={words}, characters={characters}"


# ---------------------------------------------------------------------------
# Tool 4: Text transformer (reverse / uppercase / lowercase)
# ---------------------------------------------------------------------------

@tool
def text_transform(mode: str, text: str) -> str:
    """Transform text. mode must be exactly one of: reverse, upper, lower.
    text is the text to transform, e.g. mode='upper', text='hello world'."""
    mode = str(mode).strip().lower()
    text = str(text)
    if mode == "reverse":
        return text[::-1]
    if mode == "upper":
        return text.upper()
    if mode == "lower":
        return text.lower()
    return "mode must be one of: reverse, upper, lower."


# ---------------------------------------------------------------------------
# Tool 5: Random number generator
# ---------------------------------------------------------------------------

@tool
def random_number(low: int, high: int) -> str:
    """Pick a random whole number between low and high, both included.
    Use this when asked to pick, roll or generate a random number."""
    try:
        low, high = int(low), int(high)
        if low > high:
            low, high = high, low
        return str(random.randint(low, high))
    except Exception:
        return "low and high must both be whole numbers, e.g. low=1, high=100."


def get_tools():
    """Return the list of tools the agent is allowed to use."""
    return [
        calculator,
        current_datetime,
        text_stats,
        text_transform,
        random_number,
    ]
