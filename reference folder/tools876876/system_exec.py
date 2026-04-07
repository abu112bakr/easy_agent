import subprocess
import os
import re
from langchain.tools import tool
from typing import Optional


# Dangerous commands that require confirmation (partial list)
DANGEROUS_PATTERNS = [
    r"\brm\s+-rf\s+/",
    r"\bdd\s+if=.*of=/dev/",
    r">\s*/dev/",
    r":\(\)\s*\{\s*:\|:\&\s*\};:",  # Fork bomb
    r"mkfs\.",
    r"fdisk",
]


def _is_dangerous(command: str) -> tuple[bool, str]:
    """Check if command contains dangerous patterns"""
    cmd_lower = command.lower()
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd_lower):
            return True, f"Command matches dangerous pattern: {pattern}"
    return False, ""


@tool
def shell_command(command: str, cwd: str = ".", timeout: int = 60, capture_output: bool = True) -> str:
    """Execute shell commands (Linux/Unix). Supports pipes, redirects. Has safety restrictions for destructive operations.
    
    Args:
        command: Shell command to execute (e.g., 'ls -la', 'ps aux | grep python')
        cwd: Working directory for command execution (default: current directory)
        timeout: Timeout in seconds (default: 60)
        capture_output: Capture and return stdout/stderr (default: true)
    """
    # Safety check
    is_danger, reason = _is_dangerous(command)
    if is_danger:
        return f"🚫 BLOCKED: {reason}\nCommand: {command}"
    
    try:
        # Execute via shell to support pipes, redirects, etc.
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=capture_output,
            text=True,
            timeout=timeout
        )
        
        output_lines = [
            f"🔧 Command: {command}",
            f"📁 CWD: {os.path.abspath(cwd)}",
            f"⏱️  Exit Code: {result.returncode}",
        ]
        
        if capture_output:
            if result.stdout and result.stdout.strip():
                output_lines.append(f"\n📤 STDOUT:\n{result.stdout}")
            if result.stderr and result.stderr.strip():
                output_lines.append(f"\n⚠️  STDERR:\n{result.stderr}")
            if not result.stdout.strip() and not result.stderr.strip():
                output_lines.append("\n✅ Command executed successfully (no output)")
        else:
            output_lines.append("\n✅ Command executed (output not captured)")
        
        return "\n".join(output_lines)
        
    except subprocess.TimeoutExpired:
        return f"⏰ Timeout: Command took longer than {timeout} seconds"
    except Exception as e:
        return f"❌ Error executing command: {str(e)}"