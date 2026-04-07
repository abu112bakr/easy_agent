import subprocess
import os
import re
from typing import Optional, Tuple
from langchain.tools import tool


# Dangerous commands that require confirmation
DANGEROUS_PATTERNS = [
    r"\brm\s+-rf\s+/",
    r"\bdd\s+if=.*of=/dev/",
    r"mkfs\.",
    r"fdisk",
    r">\s*/dev/",
    r":\(\)\s*\{\s*:\|:\&\s*\};:",  # Fork bomb
    r"shutdown\s+-h|reboot|power",
]


def _is_dangerous(command: str) -> Tuple[bool, str]:
    """Check if command contains dangerous patterns"""
    cmd_lower = command.lower()
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd_lower):
            return True, f"Command matches dangerous pattern: {pattern}"
    return False, ""


def _build_ssh_command(
    host: str,
    command: str,
    user: Optional[str] = None,
    port: int = 22,
    key_path: Optional[str] = None,
    strict_host_key: bool = True
) -> str:
    """Build SSH command with appropriate options"""
    ssh_parts = ["ssh"]
    
    # Add SSH options
    if not strict_host_key:
        ssh_parts.append("-o StrictHostKeyChecking=no")
        ssh_parts.append("-o UserKnownHostsFile=/dev/null")
    
    # Add identity file if provided
    if key_path:
        if not os.path.exists(key_path):
            raise FileNotFoundError(f"SSH key not found: {key_path}")
        ssh_parts.append(f"-i {key_path}")
    
    # Add port if not default
    if port != 22:
        ssh_parts.append(f"-p {port}")
    
    # Add user@host
    if user:
        ssh_parts.append(f"{user}@{host}")
    else:
        ssh_parts.append(host)
    
    # Add command
    ssh_parts.append(f"'{command}'")
    
    return " ".join(ssh_parts)


@tool
def ssh_command(host: str, command: str, user: Optional[str] = None, port: int = 22, key_path: Optional[str] = None, password: Optional[str] = None, timeout: int = 60, capture_output: bool = True, strict_host_key_check: bool = True) -> str:
    """Execute SSH commands on remote servers. Supports key-based and password authentication.
    
    Args:
        host: Remote host address (IP or hostname)
        command: Command to execute on remote server
        user: SSH username (default: current user)
        port: SSH port (default: 22)
        key_path: Path to SSH private key file (for key-based auth)
        password: SSH password (for password-based auth) - less secure
        timeout: Timeout in seconds (default: 60)
        capture_output: Capture and return stdout/stderr (default: true)
        strict_host_key_check: Enable strict host key checking (default: true)
    """
    # Validate inputs
    if not host or not command:
        return "❌ Error: 'host' and 'command' are required parameters"
    
    # Safety check
    is_danger, reason = _is_dangerous(command)
    if is_danger:
        return f"🚫 BLOCKED: {reason}\nCommand: {command}"
    
    try:
        # Build SSH command
        ssh_cmd = _build_ssh_command(
            host=host,
            command=command,
            user=user,
            port=port,
            key_path=key_path,
            strict_host_key=strict_host_key_check
        )
        
        # Handle password-based auth if provided
        input_data = None
        if password:
            # Note: This requires sshpass to be installed
            ssh_cmd = f"sshpass -p '{password}' {ssh_cmd}"
        
        # Execute SSH command
        result = subprocess.run(
            ssh_cmd,
            shell=True,
            capture_output=capture_output,
            text=True,
            timeout=timeout,
            input=input_data
        )
        
        # Format output
        output_lines = [
            f"🔧 SSH Command: {command}",
            f"🖥️  Host: {host}",
            f"👤 User: {user}" if user else "",
            f"🔌 Port: {port}" if port != 22 else "",
            f"⏱️  Exit Code: {result.returncode}",
        ]
        
        # Filter out empty strings
        output_lines = [line for line in output_lines if line]
        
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
        
    except FileNotFoundError as e:
        return f"❌ Error: {str(e)}"
    except subprocess.TimeoutExpired:
        return f"⏰ Timeout: SSH command took longer than {timeout} seconds"
    except Exception as e:
        return f"❌ Error executing SSH command: {str(e)}"


@tool
def ssh_file_transfer(source: str, destination: str, port: int = 22, key_path: Optional[str] = None, password: Optional[str] = None, timeout: int = 60, recursive: bool = False) -> str:
    """Transfer files to/from remote servers using SCP (Secure Copy)
    
    Args:
        source: Source file path (local or remote: user@host:/path/to/file)
        destination: Destination path (local or remote: user@host:/path/to/file)
        port: SSH port (default: 22)
        key_path: Path to SSH private key file
        password: SSH password (requires sshpass)
        timeout: Timeout in seconds (default: 60)
        recursive: Recursively copy directories (default: false)
    """
    if not source or not destination:
        return "❌ Error: 'source' and 'destination' are required"
    
    try:
        # Build SCP command
        scp_parts = ["scp"]
        
        # Add recursive flag
        if recursive:
            scp_parts.append("-r")
        
        # Add port if not default
        if port != 22:
            scp_parts.append(f"-P {port}")
        
        # Add identity file if provided
        if key_path:
            if not os.path.exists(key_path):
                raise FileNotFoundError(f"SSH key not found: {key_path}")
            scp_parts.append(f"-i {key_path}")
        
        # Add source and destination
        scp_parts.append(source)
        scp_parts.append(destination)
        
        scp_cmd = " ".join(scp_parts)
        
        # Handle password-based auth
        if password:
            scp_cmd = f"sshpass -p '{password}' {scp_cmd}"
        
        # Execute SCP command
        result = subprocess.run(
            scp_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        # Format output
        output_lines = [
            f"📁 File Transfer",
            f"📤 Source: {source}",
            f"📥 Destination: {destination}",
            f"⏱️  Exit Code: {result.returncode}",
        ]
        
        if result.returncode == 0:
            output_lines.append("\n✅ File transfer completed successfully")
        else:
            if result.stderr and result.stderr.strip():
                output_lines.append(f"\n⚠️  Error:\n{result.stderr}")
        
        return "\n".join(output_lines)
        
    except FileNotFoundError as e:
        return f"❌ Error: {str(e)}"
    except subprocess.TimeoutExpired:
        return f"⏰ Timeout: File transfer took longer than {timeout} seconds"
    except Exception as e:
        return f"❌ Error during file transfer: {str(e)}"
    """Execute commands on remote servers via SSH"""
    
    name = "ssh_command"
    description = "Execute SSH commands on remote servers. Supports key-based and password authentication."
    parameters = {
        "type": "object",
        "properties": {
            "host": {
                "type": "string",
                "description": "Remote host address (IP or hostname)"
            },
            "command": {
                "type": "string",
                "description": "Command to execute on remote server"
            },
            "user": {
                "type": "string",
                "description": "SSH username (default: current user)"
            },
            "port": {
                "type": "integer",
                "description": "SSH port (default: 22)"
            },
            "key_path": {
                "type": "string",
                "description": "Path to SSH private key file (for key-based auth)"
            },
            "password": {
                "type": "string",
                "description": "SSH password (for password-based auth) - less secure"
            },
            "timeout": {
                "type": "integer",
                "description": "Timeout in seconds (default: 60)"
            },
            "capture_output": {
                "type": "boolean",
                "description": "Capture and return stdout/stderr (default: true)"
            },
            "strict_host_key_check": {
                "type": "boolean",
                "description": "Enable strict host key checking (default: true)"
            }
        },
        "required": ["host", "command"],
    }
    
    # Dangerous commands that require confirmation
    dangerous_patterns = [
        r"\brm\s+-rf\s+/",
        r"\bdd\s+if=.*of=/dev/",
        r"mkfs\.",
        r"fdisk",
        r">\s*/dev/",
        r":\(\)\s*\{\s*:\|:\&\s*\};:",  # Fork bomb
        r"shutdown\s+-h|reboot|power",
    ]
    
    @staticmethod
    def _is_dangerous(command: str) -> Tuple[bool, str]:
        """Check if command contains dangerous patterns"""
        cmd_lower = command.lower()
        for pattern in SSHCommandTool.dangerous_patterns:
            if re.search(pattern, cmd_lower):
                return True, f"Command matches dangerous pattern: {pattern}"
        return False, ""
    
    @staticmethod
    def _build_ssh_command(
        host: str,
        command: str,
        user: Optional[str] = None,
        port: int = 22,
        key_path: Optional[str] = None,
        strict_host_key: bool = True
    ) -> str:
        """Build SSH command with appropriate options"""
        ssh_parts = ["ssh"]
        
        # Add SSH options
        if not strict_host_key:
            ssh_parts.append("-o StrictHostKeyChecking=no")
            ssh_parts.append("-o UserKnownHostsFile=/dev/null")
        
        # Add identity file if provided
        if key_path:
            if not os.path.exists(key_path):
                raise FileNotFoundError(f"SSH key not found: {key_path}")
            ssh_parts.append(f"-i {key_path}")
        
        # Add port if not default
        if port != 22:
            ssh_parts.append(f"-p {port}")
        
        # Add user@host
        if user:
            ssh_parts.append(f"{user}@{host}")
        else:
            ssh_parts.append(host)
        
        # Add command
        ssh_parts.append(f"'{command}'")
        
        return " ".join(ssh_parts)
    
    @staticmethod
    def execute(arguments: dict) -> str:
        host = arguments.get("host", "")
        command = arguments.get("command", "")
        user = arguments.get("user")
        port = arguments.get("port", 22)
        key_path = arguments.get("key_path")
        password = arguments.get("password")
        timeout = arguments.get("timeout", 60)
        capture = arguments.get("capture_output", True)
        strict_host_key = arguments.get("strict_host_key_check", True)
        
        # Validate inputs
        if not host or not command:
            return "❌ Error: 'host' and 'command' are required parameters"
        
        # Safety check
        is_danger, reason = SSHCommandTool._is_dangerous(command)
        if is_danger:
            return f"🚫 BLOCKED: {reason}\nCommand: {command}"
        
        try:
            # Build SSH command
            ssh_cmd = SSHCommandTool._build_ssh_command(
                host=host,
                command=command,
                user=user,
                port=port,
                key_path=key_path,
                strict_host_key=strict_host_key
            )
            
            # Handle password-based auth if provided
            input_data = None
            if password:
                # Note: This requires sshpass to be installed
                ssh_cmd = f"sshpass -p '{password}' {ssh_cmd}"
            
            # Execute SSH command
            result = subprocess.run(
                ssh_cmd,
                shell=True,
                capture_output=capture,
                text=True,
                timeout=timeout,
                input=input_data
            )
            
            # Format output
            output_lines = [
                f"🔧 SSH Command: {command}",
                f"🖥️  Host: {host}",
                f"👤 User: {user}" if user else "",
                f"🔌 Port: {port}" if port != 22 else "",
                f"⏱️  Exit Code: {result.returncode}",
            ]
            
            # Filter out empty strings
            output_lines = [line for line in output_lines if line]
            
            if capture:
                if result.stdout and result.stdout.strip():
                    output_lines.append(f"\n📤 STDOUT:\n{result.stdout}")
                if result.stderr and result.stderr.strip():
                    output_lines.append(f"\n⚠️  STDERR:\n{result.stderr}")
                if not result.stdout.strip() and not result.stderr.strip():
                    output_lines.append("\n✅ Command executed successfully (no output)")
            else:
                output_lines.append("\n✅ Command executed (output not captured)")
            
            return "\n".join(output_lines)
            
        except FileNotFoundError as e:
            return f"❌ Error: {str(e)}"
        except subprocess.TimeoutExpired:
            return f"⏰ Timeout: SSH command took longer than {timeout} seconds"
        except Exception as e:
            return f"❌ Error executing SSH command: {str(e)}"


class SSHFileTool:
    """Transfer files to/from remote servers via SCP"""
    
    name = "ssh_file_transfer"
    description = "Transfer files to/from remote servers using SCP (Secure Copy)"
    parameters = {
        "type": "object",
        "properties": {
            "source": {
                "type": "string",
                "description": "Source file path (local or remote: user@host:/path/to/file)"
            },
            "destination": {
                "type": "string",
                "description": "Destination path (local or remote: user@host:/path/to/file)"
            },
            "port": {
                "type": "integer",
                "description": "SSH port (default: 22)"
            },
            "key_path": {
                "type": "string",
                "description": "Path to SSH private key file"
            },
            "password": {
                "type": "string",
                "description": "SSH password (requires sshpass)"
            },
            "timeout": {
                "type": "integer",
                "description": "Timeout in seconds (default: 60)"
            },
            "recursive": {
                "type": "boolean",
                "description": "Recursively copy directories (default: false)"
            }
        },
        "required": ["source", "destination"],
    }
    
    @staticmethod
    def execute(arguments: dict) -> str:
        source = arguments.get("source", "")
        destination = arguments.get("destination", "")
        port = arguments.get("port", 22)
        key_path = arguments.get("key_path")
        password = arguments.get("password")
        timeout = arguments.get("timeout", 60)
        recursive = arguments.get("recursive", False)
        
        if not source or not destination:
            return "❌ Error: 'source' and 'destination' are required"
        
        try:
            # Build SCP command
            scp_parts = ["scp"]
            
            # Add recursive flag
            if recursive:
                scp_parts.append("-r")
            
            # Add port if not default
            if port != 22:
                scp_parts.append(f"-P {port}")
            
            # Add identity file if provided
            if key_path:
                if not os.path.exists(key_path):
                    raise FileNotFoundError(f"SSH key not found: {key_path}")
                scp_parts.append(f"-i {key_path}")
            
            # Add source and destination
            scp_parts.append(source)
            scp_parts.append(destination)
            
            scp_cmd = " ".join(scp_parts)
            
            # Handle password-based auth
            if password:
                scp_cmd = f"sshpass -p '{password}' {scp_cmd}"
            
            # Execute SCP command
            result = subprocess.run(
                scp_cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # Format output
            output_lines = [
                f"📁 File Transfer",
                f"📤 Source: {source}",
                f"📥 Destination: {destination}",
                f"⏱️  Exit Code: {result.returncode}",
            ]
            
            if result.returncode == 0:
                output_lines.append("\n✅ File transfer completed successfully")
            else:
                if result.stderr and result.stderr.strip():
                    output_lines.append(f"\n⚠️  Error:\n{result.stderr}")
            
            return "\n".join(output_lines)
            
        except FileNotFoundError as e:
            return f"❌ Error: {str(e)}"
        except subprocess.TimeoutExpired:
            return f"⏰ Timeout: File transfer took longer than {timeout} seconds"
        except Exception as e:
            return f"❌ Error during file transfer: {str(e)}"