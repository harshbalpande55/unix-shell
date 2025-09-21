"""
Builtin Commands Module

Handles all builtin shell commands using the Command pattern.
"""

import sys
from abc import ABC, abstractmethod
from typing import List, Dict, Type


class BuiltinCommand(ABC):
    """Abstract base class for builtin commands."""
    
    @abstractmethod
    def execute(self, args: List[str]) -> int:
        """
        Execute the builtin command.
        
        Args:
            args: Command arguments
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Get the command name."""
        pass


class ExitCommand(BuiltinCommand):
    """Exit builtin command."""
    
    def execute(self, args: List[str]) -> int:
        """Execute exit command with optional exit code."""
        if len(args) == 0:
            # No argument provided, exit with code 0
            sys.exit(0)
        elif len(args) == 1:
            # One argument provided, try to parse as integer
            try:
                exit_code = int(args[0])
                sys.exit(exit_code)
            except ValueError:
                # Invalid argument, show error and continue
                print(f"exit: {args[0]}: numeric argument required")
                return 1
        else:
            # Too many arguments, show error and continue
            print("exit: too many arguments")
            return 1
    
    def get_name(self) -> str:
        return "exit"


class EchoCommand(BuiltinCommand):
    """Echo builtin command."""
    
    def execute(self, args: List[str]) -> int:
        """Execute echo command - prints arguments separated by spaces."""
        if args:
            # Join all arguments with spaces and print
            print(" ".join(args))
        else:
            # No arguments, print empty line
            print()
        return 0
    
    def get_name(self) -> str:
        return "echo"


class BuiltinRegistry:
    """Registry for builtin commands using Registry pattern."""
    
    def __init__(self):
        self._commands: Dict[str, BuiltinCommand] = {}
        self._register_default_commands()
    
    def _register_default_commands(self):
        """Register default builtin commands."""
        self.register(ExitCommand())
        self.register(EchoCommand())
    
    def register(self, command: BuiltinCommand):
        """Register a builtin command."""
        self._commands[command.get_name()] = command
    
    def get_command(self, name: str) -> BuiltinCommand:
        """Get a builtin command by name."""
        return self._commands.get(name)
    
    def is_builtin(self, name: str) -> bool:
        """Check if a command is a builtin."""
        return name in self._commands
    
    def list_commands(self) -> List[str]:
        """List all registered builtin commands."""
        return list(self._commands.keys())
