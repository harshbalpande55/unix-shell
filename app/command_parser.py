"""
Command Parser Module

Handles parsing of shell commands and arguments.
"""

from typing import List, Tuple


class CommandParser:
    """Parses shell commands and arguments."""
    
    @staticmethod
    def parse_command(input_line: str) -> Tuple[str, List[str]]:
        """
        Parse a command line into command and arguments.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            Tuple of (command, arguments_list)
        """
        if not input_line.strip():
            return "", []
        
        parts = input_line.strip().split()
        command = parts[0]
        arguments = parts[1:] if len(parts) > 1 else []
        
        return command, arguments
