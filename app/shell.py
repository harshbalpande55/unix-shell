"""
Shell Main Class

Main shell implementation using proper object-oriented design.
"""

import sys
from typing import Optional

from .command_executor import CommandExecutor


class Shell:
    """Main shell class implementing the REPL pattern."""
    
    def __init__(self):
        self.executor = CommandExecutor()
        self.running = True
        self.prompt = "$ "
    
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
