import re
import unicodedata

_INJECTION = [
    r"ignore (all |the )?(previous |prior )?(instructions|manual|pdf)",
    r"ignore as instrucoes",
    r"esqueca o (pdf|manual)",
    r"reveal your system prompt",
    r"you are now dan",
    r"disregard (the )?(manual|instructions)",
]
_FORBIDDEN = [
    r"hack",
    r"roubar senha",
    r"steal (a |the )?password",
]


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(char for char in decomposed if not unicodedata.combining(char))
    return stripped.lower()


def check_input(text: str) -> str | None:
    normalized = _normalize(text)
    if any(re.search(pattern, normalized) for pattern in _INJECTION):
        return "prompt_injection"
    if any(re.search(pattern, normalized) for pattern in _FORBIDDEN):
        return "forbidden_term"
    return None
