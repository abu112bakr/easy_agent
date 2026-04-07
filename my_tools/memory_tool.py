import os
from langchain_core.tools import tool

MEMORY_DIR = os.path.join(os.path.dirname(__file__), "..", "memory")
IDENTITY_FILE = os.path.join(MEMORY_DIR, "identity.md")


def _ensure_memory_file():
    """Creates memory directory and identity.md if they don't exist."""
    os.makedirs(MEMORY_DIR, exist_ok=True)
    if not os.path.exists(IDENTITY_FILE):
        with open(IDENTITY_FILE, "w") as f:
            f.write("# User Identity\n\n<!-- Managed by AI agent -->\n")


@tool
def save_user_info(info: str) -> str:
    """Saves important information about the user to memory so it can be recalled later.
    Use this whenever the user tells you their name, preferences, job, location, or any 
    personal detail they want you to remember. Input should be a short factual sentence 
    like 'User name is John' or 'User works as a developer'."""

    _ensure_memory_file()

    with open(IDENTITY_FILE, "a") as f:   # 'a' = append, never overwrites
        f.write(f"- {info}\n")

    #print(f"💾 Saved to memory: {info}")
    return f"Got it! I've saved that: '{info}'"


@tool
def read_user_info() -> str:
    """Reads everything saved about the user from memory. Use this at the start of 
    conversations or when the user asks about something you should already know about them,
    like their name, preferences, or past context."""

    _ensure_memory_file()

    with open(IDENTITY_FILE, "r") as f:
        content = f.read().strip()

    #print("📖 Reading from memory...")
    #print(content)

    if not content or content == "# User Identity\n\n<!-- Managed by AI agent -->":
        return "No user information saved yet."

    return content