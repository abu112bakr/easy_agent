import subprocess
from langchain.tools import tool


@tool
def ollama_run(model: str, prompt: str) -> str:
    """Run a prompt with an Ollama model
    
    Args:
        model: Model name to run
        prompt: Prompt to send to the model
    """
    try:
        result = subprocess.run(
            ["ollama", "run", model, prompt],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def ollama_pull(model: str) -> str:
    """Pull a model from the Ollama registry
    
    Args:
        model: Model name to pull
    """
    try:
        result = subprocess.run(
            ["ollama", "pull", model],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def ollama_list_models() -> str:
    """List all locally available Ollama models"""
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def ollama_running_models() -> str:
    """List currently running Ollama models"""
    try:
        result = subprocess.run(
            ["ollama", "ps"],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def ollama_stop_model(model: str) -> str:
    """Stop a running Ollama model
    
    Args:
        model: Model name to stop
    """
    try:
        result = subprocess.run(
            ["ollama", "stop", model],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def ollama_remove_model(model: str) -> str:
    """Remove a local Ollama model
    
    Args:
        model: Model name to remove
    """
    try:
        result = subprocess.run(
            ["ollama", "rm", model],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {str(e)}"