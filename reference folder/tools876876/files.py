from langchain.tools import tool


@tool
def write_file(path: str, content: str) -> str:
    """Write content to a file
    
    Args:
        path: File path to write
        content: Content to write
    """
    with open(path, "w") as f:
        f.write(content)
    return f"Written to {path}"


@tool
def read_file(path: str) -> str:
    """Read a file's contents
    
    Args:
        path: File path to read
    """
    try:
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File not found: {path}"