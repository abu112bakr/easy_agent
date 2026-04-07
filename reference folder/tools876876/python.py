
    
import subprocess
from langchain.tools import tool


@tool
def run_python(code: str) -> str:
    """Execute Python code and return output
    
    Args:
        code: Python code to run
    """
    result = subprocess.run(
        ["python3", "-c", code],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.stdout or result.stderr