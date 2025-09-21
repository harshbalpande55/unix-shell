"""
Shell Main Class

Main shell implementation using proper object-oriented design.
"""

import sys
import readline
from typing import Optional

from .command_executor import CommandExecutor
from .autocompletion import Autocompletion


class Shell:
    """Main shell class implementing the REPL pattern."""
    
    def __init__(self):
        self.executor = CommandExecutor()
        self.autocompletion = Autocompletion(self.executor.builtin_registry)
        self.running = True
        self.prompt = "$ "
        self._setup_readline()
    
    def _setup_readline(self):
        """Setup readline for autocompletion."""
        # Set up tab completion
        readline.set_completer(self._completer)
        readline.parse_and_bind("tab: complete")
        
        # Set up history
        readline.set_history_length(1000)
        
        # Try to load history file
        try:
            readline.read_history_file('.shell_history')
        except FileNotFoundError:
            pass
    
    def _completer(self, text: str, state: int) -> Optional[str]:
        """Readline completer function."""
        if state == 0:
            # Get the current line and cursor position
            line = readline.get_line_buffer()
            cursor_pos = readline.get_begidx()
            
            # Get completions
            completions, _ = self.autocompletion.complete(line, cursor_pos)
            
            # Store completions for this completion session
            if not hasattr(self, '_current_completions'):
                self._current_completions = []
            self._current_completions = completions
        
        # Return the completion at the given state
        if state < len(self._current_completions):
            completion = self._current_completions[state]
            # Add space after command completions
            if self._is_command_completion(line, cursor_pos):
                completion += " "
            return completion
        return None
    
    def _is_command_completion(self, line: str, cursor_pos: int) -> bool:
        """Check if we're completing a command (first word)."""
        before_cursor = line[:cursor_pos].strip()
        return not before_cursor or len(before_cursor.split()) <= 1
    
    def run(self):
        """Main shell loop - Read-Eval-Print Loop (REPL)."""
        while self.running:
            try:
                # Print prompt
                sys.stdout.write(self.prompt)
                sys.stdout.flush()
                
                # Read user input
                try:
                    command_line = input()
                except EOFError:
                    # Handle Ctrl+D (EOF)
                    break
                
                # Add to history
                if command_line.strip():
                    readline.add_history(command_line)
                
                # Execute command
                exit_code = self.executor.execute(command_line)
                
                # Check if we should continue (exit command will terminate the process)
                if exit_code is not None and exit_code != 0:
                    # Handle non-zero exit codes if needed
                    pass
                    
            except KeyboardInterrupt:
                # Handle Ctrl+C
                print()  # Print newline after ^C
                continue
            except Exception as e:
                print(f"Shell error: {e}")
                continue
    
    def stop(self):
        """Stop the shell."""
        self.running = False
    
    def set_prompt(self, prompt: str):
        """Set the shell prompt."""
        self.prompt = prompt
    
    def save_history(self):
        """Save command history to file."""
        try:
            readline.write_history_file('.shell_history')
        except Exception:
            pass  # Ignore errors when saving history
