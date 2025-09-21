"""
Shell Main Class

Main shell implementation using proper object-oriented design.
"""

import sys
import os
import readline
from typing import Optional, List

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
        """Setup readline for autocompletion and history navigation."""
        # Set up tab completion
        readline.set_completer(self._completer)
        readline.parse_and_bind("tab: complete")
        
        # Configure readline delimiters
        readline.set_completer_delims(' \t\n')
        
        # Arrow key navigation is handled automatically by readline
        # when history is enabled and commands are added to history
        
        # Try to prevent automatic space addition
        try:
            readline.parse_and_bind("set disable-completion off")
        except:
            pass
        
        # Set up history
        readline.set_history_length(1000)
        
        # Load history from HISTFILE environment variable if set
        histfile = os.environ.get('HISTFILE')
        if histfile:
            try:
                readline.read_history_file(histfile)
            except (OSError, IOError):
                # File doesn't exist or can't be read, that's fine
                pass
        
        # Initialize completion state
        self._completion_state = {
            'last_text': '',
            'count': 0
        }
        
        # Store HISTFILE path for saving on exit
        self._histfile = os.environ.get('HISTFILE')
    
    def _save_history(self):
        """Save current history to HISTFILE if set."""
        if self._histfile:
            try:
                readline.write_history_file(self._histfile)
            except (OSError, IOError):
                # If we can't write to the file, that's fine
                pass
    
    def _completer(self, text: str, state: int) -> Optional[str]:
        """Readline completer function."""
        if state == 0:
            # Get the current line and cursor position
            line = readline.get_line_buffer()
            cursor_pos = readline.get_begidx()
            
            # Reset the tab counter if text is modified
            if self._completion_state['last_text'] != text:
                self._completion_state['count'] = 0
                self._completion_state['last_text'] = text
            
            # Get completions
            completions, _ = self.autocompletion.complete(line, cursor_pos)
            
            # Store completions for this completion session
            if not hasattr(self, '_current_completions'):
                self._current_completions = []
            self._current_completions = completions
            
            # Handle multiple completions for command context
            if len(completions) > 1 and self._is_command_completion(line, cursor_pos):
                if self._completion_state['count'] == 0:
                    # Check if all matches start with the first match (partial completion)
                    if all(match.startswith(completions[0]) for match in completions[1:]):
                        return completions[0]
                    
                    # Ring bell for multiple completions
                    sys.stdout.write('\a')
                    self._completion_state['count'] += 1
                    return None
                else:
                    # Show list of completions
                    print('\n' + '  '.join(completions))
                    sys.stdout.write('$ ' + text)
                    return None
        
        # Return the completion at the given state
        if state < len(self._current_completions):
            completion = self._current_completions[state]
            # Add space after command completions
            if self._is_command_completion(readline.get_line_buffer(), readline.get_begidx()):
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
                # Read user input with prompt
                try:
                    command_line = input(self.prompt)
                except EOFError:
                    # Handle Ctrl+D (EOF)
                    self._save_history()
                    break
                
                # Add history -a commands to history BEFORE execution so they can append themselves
                if command_line.strip() and command_line.strip().startswith('history -a '):
                    current_length = readline.get_current_history_length()
                    if current_length == 0 or readline.get_history_item(current_length) != command_line:
                        readline.add_history(command_line)
                
                # Add exit commands to history BEFORE execution so they can be saved
                if command_line.strip() and command_line.strip().startswith('exit'):
                    current_length = readline.get_current_history_length()
                    if current_length == 0 or readline.get_history_item(current_length) != command_line:
                        readline.add_history(command_line)
                    # Save history before executing exit command
                    self._save_history()
                
                # Execute command (this will handle history expansion)
                exit_code = self.executor.execute(command_line)
                
                # Add to history after execution (only if not empty and not already the last command)
                # Don't add history -r commands to history as they load history from file
                # Don't add history -a commands as they were already added before execution
                # Don't add exit commands as they were already added before execution
                if command_line.strip() and not command_line.strip().startswith('history -r') and not command_line.strip().startswith('history -a ') and not command_line.strip().startswith('exit'):
                    current_length = readline.get_current_history_length()
                    if current_length == 0 or readline.get_history_item(current_length) != command_line:
                        readline.add_history(command_line)
                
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
