"""
Autocompletion Module

Handles tab completion for commands, arguments, and file paths.
"""

import os
import glob
from typing import List, Tuple, Optional
from .builtins import BuiltinRegistry


class Autocompletion:
    """Handles shell autocompletion functionality."""
    
    def __init__(self, builtin_registry: BuiltinRegistry):
        self.builtin_registry = builtin_registry
    
    def complete(self, input_line: str, cursor_position: int) -> Tuple[List[str], int]:
        """
        Perform autocompletion on the input line.
        
        Args:
            input_line: Current input line
            cursor_position: Current cursor position
            
        Returns:
            Tuple of (completion_matches, new_cursor_position)
        """
        if not input_line.strip():
            return [], cursor_position
        
        # Find the word being completed
        word_start, word_end = self._find_word_boundaries(input_line, cursor_position)
        current_word = input_line[word_start:word_end]
        
        # Determine completion context
        context = self._get_completion_context(input_line, word_start)
        
        # Get completions based on context
        completions = self._get_completions(current_word, context)
        
        # If only one completion, use it
        if len(completions) == 1:
            completion = completions[0]
            new_line = input_line[:word_start] + completion + input_line[word_end:]
            new_cursor = word_start + len(completion)
            return [completion], new_cursor
        
        # If multiple completions, find common prefix
        elif len(completions) > 1:
            common_prefix = self._find_common_prefix(completions)
            if common_prefix and common_prefix != current_word:
                # Check if we can do partial completion (one is prefix of another)
                if self._can_do_partial_completion(completions, common_prefix):
                    new_line = input_line[:word_start] + common_prefix + input_line[word_end:]
                    new_cursor = word_start + len(common_prefix)
                    return completions, new_cursor  # Return original completions for shell to handle
                else:
                    # Regular multiple completion behavior
                    new_line = input_line[:word_start] + common_prefix + input_line[word_end:]
                    new_cursor = word_start + len(common_prefix)
                    return completions, new_cursor
            else:
                # Show all completions
                return completions, cursor_position
        
        return [], cursor_position
    
    def _find_word_boundaries(self, text: str, cursor_pos: int) -> Tuple[int, int]:
        """Find the start and end of the word at cursor position."""
        if cursor_pos >= len(text):
            cursor_pos = len(text) - 1
        
        # Find word start
        start = cursor_pos
        while start > 0 and not text[start - 1].isspace():
            start -= 1
        
        # Find word end
        end = cursor_pos
        while end < len(text) and not text[end].isspace():
            end += 1
        
        return start, end
    
    def _get_completion_context(self, input_line: str, word_start: int) -> str:
        """Determine the completion context (command, argument, etc.)."""
        # Get the part of the line before the current word
        before_word = input_line[:word_start].strip()
        
        if not before_word:
            return "command"
        
        # Split into words
        words = before_word.split()
        
        if len(words) == 0:
            return "command"
        elif len(words) == 1:
            return "argument"
        else:
            return "argument"
    
    def _get_completions(self, current_word: str, context: str) -> List[str]:
        """Get completions based on current word and context."""
        if context == "command":
            return self._complete_commands(current_word)
        else:
            return self._complete_arguments(current_word)
    
    def _complete_commands(self, current_word: str) -> List[str]:
        """Complete command names (builtins and executables)."""
        completions = []
        
        # Complete builtin commands
        builtin_commands = self.builtin_registry.list_commands()
        for cmd in builtin_commands:
            if cmd.startswith(current_word):
                completions.append(cmd)
        
        # Complete executable files in PATH
        path_dirs = os.environ.get('PATH', '').split(os.pathsep)
        for directory in path_dirs:
            if not directory:
                continue
            
            try:
                for filename in os.listdir(directory):
                    if filename.startswith(current_word):
                        filepath = os.path.join(directory, filename)
                        if os.path.isfile(filepath) and os.access(filepath, os.X_OK):
                            completions.append(filename)
            except (OSError, PermissionError):
                continue
        
        return sorted(list(set(completions)))
    
    def _complete_arguments(self, current_word: str) -> List[str]:
        """Complete arguments (file paths, etc.)."""
        completions = []
        
        # Handle file path completion
        if '/' in current_word:
            # Path completion
            dir_path = os.path.dirname(current_word)
            filename = os.path.basename(current_word)
            
            if not dir_path:
                dir_path = "."
            
            try:
                for item in os.listdir(dir_path):
                    if item.startswith(filename):
                        full_path = os.path.join(dir_path, item)
                        if os.path.isdir(full_path):
                            completions.append(full_path + "/")
                        else:
                            completions.append(full_path)
            except (OSError, PermissionError):
                pass
        else:
            # Current directory completion
            try:
                for item in os.listdir("."):
                    if item.startswith(current_word):
                        if os.path.isdir(item):
                            completions.append(item + "/")
                        else:
                            completions.append(item)
            except (OSError, PermissionError):
                pass
        
        return sorted(completions)
    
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
    
    def _can_do_partial_completion(self, completions: List[str], common_prefix: str) -> bool:
        """Check if we can do partial completion (one executable is prefix of another)."""
        # Check if any completion is a prefix of another
        for i, completion1 in enumerate(completions):
            for j, completion2 in enumerate(completions):
                if i != j and completion1.startswith(completion2):
                    return True
                if i != j and completion2.startswith(completion1):
                    return True
        return False
    
    def show_completions(self, completions: List[str]) -> None:
        """Display available completions."""
        if not completions:
            return
        
        # Group completions by type
        dirs = [c for c in completions if c.endswith('/')]
        files = [c for c in completions if not c.endswith('/')]
        
        print()  # New line
        
        # Show directories first
        if dirs:
            print("Directories:")
            for d in sorted(dirs):
                print(f"  {d}")
        
        # Show files
        if files:
            print("Files:")
            for f in sorted(files):
                print(f"  {f}")
        
        # Show prompt again
        print("$ ", end="", flush=True)
