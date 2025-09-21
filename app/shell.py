"""
Shell Main Class

Main shell implementation using proper object-oriented design.
"""

import sys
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
        """Setup readline for autocompletion."""
        # Set up tab completion
        readline.set_completer(self._completer)
        readline.parse_and_bind("tab: complete")
        
        # Configure readline delimiters
        readline.set_completer_delims(' \t\n')
        
        # Try to prevent automatic space addition
        try:
            readline.parse_and_bind("set disable-completion off")
        except:
            pass
        
        # Set up history
        readline.set_history_length(1000)
        
        # Initialize completion state
        self._completion_state = {
            'last_line': '',
            'last_cursor': 0,
            'tab_count': 0,
            'last_completions': []
        }
        self._original_completions = []
        
        # Try to load history file
        try:
            readline.read_history_file('.shell_history')
        except FileNotFoundError:
            pass
    
    def _completer(self, text: str, state: int) -> Optional[str]:
        """Readline completer function."""
        # Debug: print all calls
        if 'xyz' in text or 'xyz' in readline.get_line_buffer():
            print(f"DEBUG: Completer called with text='{text}', state={state}", file=sys.stderr)
        
        if state == 0:
            # Get the current line and cursor position
            line = readline.get_line_buffer()
            cursor_pos = readline.get_begidx()
            
            # Check if this is the same completion context as before
            if (line == self._completion_state['last_line'] and 
                cursor_pos == self._completion_state['last_cursor']):
                # Same context, increment tab count
                self._completion_state['tab_count'] += 1
            else:
                # New context, reset tab count
                self._completion_state['tab_count'] = 1
                self._completion_state['last_line'] = line
                self._completion_state['last_cursor'] = cursor_pos
            
            # Get completions
            completions, _ = self.autocompletion.complete(line, cursor_pos)
            self._completion_state['last_completions'] = completions
            
            # Store original completions before they get modified
            if not hasattr(self, '_original_completions'):
                self._original_completions = []
            # Only update original completions if we have multiple completions
            if len(completions) > 1:
                self._original_completions = completions
            
            # Store completions for this completion session
            if not hasattr(self, '_current_completions'):
                self._current_completions = []
            self._current_completions = completions
            
            # Handle multiple completions for command context
            if (len(completions) > 1 and 
                self._is_command_completion(line, cursor_pos) and
                self._completion_state['tab_count'] == 1):
                # First TAB press for multiple matches - ring bell
                sys.stdout.write('\a')
                sys.stdout.flush()
                return None
            elif (len(completions) > 1 and 
                  self._is_command_completion(line, cursor_pos) and
                  self._completion_state['tab_count'] == 2):
                # Second TAB press for multiple matches - show list
                self._show_completion_list(completions)
                return None
        
        # Return the completion at the given state
        if state < len(self._current_completions):
            completion = self._current_completions[state]
            # Debug: print what we're returning
            if 'xyz' in completion:
                print(f"DEBUG: Returning completion '{completion}' for state {state}", file=sys.stderr)
            
            # If we have multiple completions and this is a partial completion case,
            # return the common prefix for the first state
            if (len(self._current_completions) > 1 and 
                state == 0 and 
                self._is_command_completion(line, cursor_pos) and
                self._can_do_partial_completion(self._current_completions)):
                # Return the common prefix
                common_prefix = self._find_common_prefix(self._current_completions)
                if self._is_partial_completion(common_prefix):
                    return common_prefix
                else:
                    return common_prefix + " "
            
            # Add space after command completions only if it's a complete command
            if (self._is_command_completion(line, cursor_pos) and 
                len(self._current_completions) == 1 and
                not self._is_partial_completion(completion)):
                completion += " "
            # For partial completions, ensure no trailing space
            if self._is_partial_completion(completion.rstrip()):
                completion = completion.rstrip()
            return completion
        return None
    
    def _is_command_completion(self, line: str, cursor_pos: int) -> bool:
        """Check if we're completing a command (first word)."""
        before_cursor = line[:cursor_pos].strip()
        return not before_cursor or len(before_cursor.split()) <= 1
    
    def _is_partial_completion(self, completion: str) -> bool:
        """Check if this is a partial completion (ends with underscore or is a common prefix)."""
        return completion.endswith('_') or self._is_common_prefix_completion(completion)
    
    def _can_do_partial_completion(self, completions: List[str]) -> bool:
        """Check if we can do partial completion (one executable is prefix of another)."""
        # Check if any completion is a prefix of another
        for i, completion1 in enumerate(completions):
            for j, completion2 in enumerate(completions):
                if i != j and completion1.startswith(completion2):
                    return True
                if i != j and completion2.startswith(completion1):
                    return True
        return False
    
    def _find_common_prefix(self, completions: List[str]) -> str:
        """Find the common prefix of all completions."""
        if not completions:
            return ""
        
        if len(completions) == 1:
            return completions[0]
        
        # Find the shortest string
        shortest = min(completions, key=len)
        
        # Find common prefix
        for i, char in enumerate(shortest):
            for completion in completions:
                if i >= len(completion) or completion[i] != char:
                    return shortest[:i]
        
        return shortest
    
    def _is_common_prefix_completion(self, completion: str) -> bool:
        """Check if this completion is a common prefix that can be extended further."""
        # This is a heuristic: if the completion ends with a word that could be extended
        # and we have multiple original completions, it's likely a partial completion
        return (len(self._original_completions) > 1 and 
                any(comp.startswith(completion) and comp != completion 
                    for comp in self._original_completions))
    
    def _show_completion_list(self, completions: List[str]) -> None:
        """Show list of completions separated by 2 spaces."""
        # Print newline
        sys.stdout.write('\n')
        # Print completions separated by 2 spaces
        sys.stdout.write('  '.join(completions))
        # Print newline and prompt with current line
        sys.stdout.write('\n')
        current_line = readline.get_line_buffer()
        sys.stdout.write(self.prompt + current_line)
        sys.stdout.flush()
    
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
