"""
Pipeline Parser Module

Handles parsing of shell pipeline operators (|) to split commands.
"""

from typing import List, Tuple
from .command_parser import CommandParser


class PipelineParser:
    """Parses pipeline operators from command input."""
    
    def __init__(self):
        self.command_parser = CommandParser()
    
    def parse_pipeline(self, input_line: str) -> List[Tuple[str, List[str]]]:
        """
        Parse a command line into a pipeline of commands.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            List of (command, arguments) tuples for each command in the pipeline
        """
        if not input_line.strip():
            return []
        
        # Split by | while respecting quotes
        pipeline_commands = self._split_by_pipe(input_line.strip())
        
        # Parse each command in the pipeline
        parsed_commands = []
        for cmd_line in pipeline_commands:
            if cmd_line.strip():
                command, args = self.command_parser.parse_command(cmd_line.strip())
                parsed_commands.append((command, args))
        
        return parsed_commands
    
    def _split_by_pipe(self, text: str) -> List[str]:
        """
        Split text by | while respecting quotes and backslashes.
        
        Args:
            text: Input text to split
            
        Returns:
            List of command strings
        """
        result = []
        current = ""
        in_single_quotes = False
        in_double_quotes = False
        i = 0
        
        while i < len(text):
            char = text[i]
            
            if char == '\\':
                # Handle backslash escaping
                if i + 1 < len(text):
                    i += 1
                    next_char = text[i]
                    current += char + next_char
                else:
                    current += char
            elif char == "'" and not in_double_quotes:
                # Single quote
                in_single_quotes = not in_single_quotes
                current += char
            elif char == '"' and not in_single_quotes:
                # Double quote
                in_double_quotes = not in_double_quotes
                current += char
            elif char == '|' and not in_single_quotes and not in_double_quotes:
                # Pipeline operator outside quotes
                result.append(current.strip())
                current = ""
            else:
                # Regular character
                current += char
            
            i += 1
        
        # Add the last command if there is one
        if current.strip():
            result.append(current.strip())
        
        return result
