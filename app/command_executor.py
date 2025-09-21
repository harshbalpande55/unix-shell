"""
Command Executor Module

Handles execution of both builtin and external commands.
"""

import subprocess
import sys
from typing import List, Optional

from .builtins import BuiltinRegistry
from .command_parser import CommandParser


class CommandExecutor:
    """Executes shell commands using Strategy pattern."""
    
    def __init__(self):
        self.builtin_registry = BuiltinRegistry()
        self.parser = CommandParser()
    
    def execute(self, input_line: str) -> int:
        """
        Execute a command line.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        if not input_line.strip():
            return 0
        
        command, args = self.parser.parse_command(input_line)
        
        # Check if it's a builtin command
        if self.builtin_registry.is_builtin(command):
            builtin_cmd = self.builtin_registry.get_command(command)
            return builtin_cmd.execute(args)
        
        # Handle external commands (for now, show command not found)
        print(f"{input_line}: command not found")
        return 127  # Standard "command not found" exit code
    
    def execute_external_command(self, command: str, args: List[str]) -> int:
        """
        Execute an external command (placeholder for future implementation).
        
        Args:
            command: Command name
            args: Command arguments
            
        Returns:
            Exit code from the external command
        """
        # TODO: Implement external command execution
        # This would use subprocess to run external programs
        try:
            result = subprocess.run([command] + args, capture_output=True, text=True)
            return result.returncode
        except FileNotFoundError:
            print(f"{command}: command not found")
            return 127
        except Exception as e:
            print(f"Error executing {command}: {e}")
            return 1
