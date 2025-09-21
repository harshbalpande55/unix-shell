"""
Builtin Commands Module

Handles all builtin shell commands using the Command pattern.
"""

import os
import sys
import readline
from abc import ABC, abstractmethod
from typing import List, Dict, Type


class BuiltinCommand(ABC):
    """Abstract base class for builtin commands."""
    
    @abstractmethod
    def execute(self, args: List[str], stdin_input: str = None) -> int:
        """
        Execute the builtin command.
        
        Args:
            args: Command arguments
            stdin_input: Input from stdin (for pipeline support)
            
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
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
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
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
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


class TypeCommand(BuiltinCommand):
    """Type builtin command - shows how a command would be interpreted."""
    
    def __init__(self, builtin_registry):
        self.builtin_registry = builtin_registry
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
        """Execute type command - shows command type information."""
        if not args:
            print("type: missing argument")
            return 1
        
        for command_name in args:
            self._show_command_type(command_name)
        
        return 0
    
    def _show_command_type(self, command_name: str):
        """Show the type of a command."""
        # Check if it's a builtin command
        if self.builtin_registry.is_builtin(command_name):
            print(f"{command_name} is a shell builtin")
            return
        
        # Check if it's an external command in PATH
        executable_path = self._find_executable(command_name)
        if executable_path:
            print(f"{command_name} is {executable_path}")
            return
        
        # Command not found
        print(f"{command_name} not found")
    
    def _find_executable(self, command_name: str) -> str:
        """Find executable in PATH directories."""
        path_dirs = os.environ.get('PATH', '').split(os.pathsep)
        
        for directory in path_dirs:
            if not directory:
                continue
            
            executable_path = os.path.join(directory, command_name)
            if os.path.isfile(executable_path) and os.access(executable_path, os.X_OK):
                return executable_path
        
        return None
    
    def get_name(self) -> str:
        return "type"


class PwdCommand(BuiltinCommand):
    """Pwd builtin command - prints current working directory."""
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
        """Execute pwd command - prints current working directory."""
        if args:
            print("pwd: too many arguments")
            return 1
        
        try:
            current_dir = os.getcwd()
            print(current_dir)
            return 0
        except OSError as e:
            print(f"pwd: {e}")
            return 1
    
    def get_name(self) -> str:
        return "pwd"


class CdCommand(BuiltinCommand):
    """Cd builtin command - changes current working directory."""
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
        """Execute cd command - changes current working directory."""
        if len(args) > 1:
            print("cd: too many arguments")
            return 1
        
        # Default to home directory if no arguments
        target_dir = args[0] if args else "~"
        
        # Expand ~ to home directory
        target_dir = os.path.expanduser(target_dir)
        
        try:
            os.chdir(target_dir)
            return 0
        except FileNotFoundError:
            print(f"cd: {target_dir}: No such file or directory")
            return 1
        except NotADirectoryError:
            print(f"cd: {target_dir}: Not a directory")
            return 1
        except PermissionError:
            print(f"cd: {target_dir}: Permission denied")
            return 1
        except OSError as e:
            print(f"cd: {target_dir}: {e}")
            return 1
    
    def get_name(self) -> str:
        return "cd"


class HistoryCommand(BuiltinCommand):
    """History builtin command - lists previously executed commands and manages history files."""
    
    def execute(self, args: List[str], stdin_input: str = None) -> int:
        """Execute history command with support for file operations."""
        # Handle options
        if args and args[0].startswith('-'):
            option = args[0]
            if len(args) < 2:
                print("history: filename required")
                return 1
            
            filename = args[1]
            
            if option == '-r':
                # Read history from file
                return self._read_history_from_file(filename)
            elif option == '-w':
                # Write history to file
                return self._write_history_to_file(filename)
            elif option == '-a':
                # Append history to file
                return self._append_history_to_file(filename)
            else:
                print(f"history: invalid option {option}")
                return 1
        
        # Handle numeric argument (limit)
        if len(args) > 1:
            print("history: too many arguments")
            return 1
        
        # Get the current history length
        history_length = readline.get_current_history_length()
        
        # Determine how many entries to show
        if args:
            try:
                limit = int(args[0])
                if limit < 0:
                    print("history: invalid number")
                    return 1
                # Show only the last 'limit' entries
                start_index = max(1, history_length - limit + 1)
            except ValueError:
                print("history: invalid number")
                return 1
        else:
            # Show all history entries
            start_index = 1
        
        # Display history with line numbers
        for i in range(start_index, history_length + 1):
            # Get history item (1-indexed)
            history_item = readline.get_history_item(i)
            if history_item:
                print(f"{i:4d}  {history_item}")
        
        return 0
    
    def _read_history_from_file(self, filename: str) -> int:
        """Read history from file."""
        try:
            readline.read_history_file(filename)
            return 0
        except (OSError, IOError) as e:
            print(f"history: {filename}: {e}")
            return 1
    
    def _write_history_to_file(self, filename: str) -> int:
        """Write history to file."""
        try:
            readline.write_history_file(filename)
            return 0
        except (OSError, IOError) as e:
            print(f"history: {filename}: {e}")
            return 1
    
    def _append_history_to_file(self, filename: str) -> int:
        """Append history to file."""
        try:
            # Read existing history from file to avoid duplicates
            existing_commands = set()
            try:
                with open(filename, 'r') as f:
                    for line in f:
                        existing_commands.add(line.strip())
            except FileNotFoundError:
                # File doesn't exist yet, that's fine
                pass
            
            # Get current history length
            history_length = readline.get_current_history_length()
            
            # Append only new entries to file
            with open(filename, 'a') as f:
                for i in range(1, history_length + 1):
                    history_item = readline.get_history_item(i)
                    if history_item:
                        # Special case: only append the current history -a command, not future ones
                        if history_item.startswith('history -a ') and history_item.endswith(filename):
                            # Only append if this is the last occurrence in history (the current one being executed)
                            is_current_command = True
                            for j in range(i + 1, history_length + 1):
                                future_item = readline.get_history_item(j)
                                if future_item == history_item:
                                    is_current_command = False
                                    break
                            if is_current_command:
                                f.write(f"{history_item}\n")
                        # Regular commands: only append if not already in file
                        elif history_item not in existing_commands:
                            f.write(f"{history_item}\n")
                            existing_commands.add(history_item)  # Track what we've written
            
            return 0
        except (OSError, IOError) as e:
            print(f"history: {filename}: {e}")
            return 1
    
    def get_name(self) -> str:
        return "history"


class BuiltinRegistry:
    """Registry for builtin commands using Registry pattern."""
    
    def __init__(self):
        self._commands: Dict[str, BuiltinCommand] = {}
        self._register_default_commands()
    
    def _register_default_commands(self):
        """Register default builtin commands."""
        self.register(ExitCommand())
        self.register(EchoCommand())
        self.register(PwdCommand())
        self.register(CdCommand())
        self.register(HistoryCommand())
        # Register type command after other commands are registered
        self.register(TypeCommand(self))
    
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
