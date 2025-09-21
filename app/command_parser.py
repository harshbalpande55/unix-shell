"""
Command Parser Module

Handles parsing of shell commands and arguments with proper quoting support.
"""

import re
from typing import List, Tuple


class CommandParser:
    """Parses shell commands and arguments with quoting support."""
    
    @staticmethod
    def parse_command(input_line: str) -> Tuple[str, List[str]]:
        """
        Parse a command line into command and arguments with proper quoting.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            Tuple of (command, arguments_list)
        """
        if not input_line.strip():
            return "", []
        
        # Use regex to split by spaces while respecting quotes
        parts = CommandParser._split_with_quotes(input_line.strip())
        
        if not parts:
            return "", []
        
        command = parts[0]
        arguments = parts[1:] if len(parts) > 1 else []
        
        return command, arguments
    
    @staticmethod
    def _split_with_quotes(text: str) -> List[str]:
        """
        Split text by spaces while respecting quotes and backslashes.
        
        Args:
            text: Input text to split
            
        Returns:
            List of parsed arguments
        """
        result = []
        current = ""
        in_single_quotes = False
        in_double_quotes = False
        i = 0
        
        while i < len(text):
            char = text[i]
            
            if char == '\\':
                if in_single_quotes:
                    # In single quotes, backslashes are literal
                    current += char
                elif in_double_quotes:
                    # In double quotes, backslashes escape certain characters
                    if i + 1 < len(text):
                        i += 1
                        next_char = text[i]
                        if next_char in ['"', '\\', '$', '`', 'n']:
                            # Special handling for \n - interpret as newline
                            if next_char == 'n':
                                current += '\n'
                            else:
                                current += next_char
                        else:
                            # For other characters, preserve the backslash and character literally
                            current += '\\' + next_char
                    else:
                        current += char
                else:
                    # Outside quotes, backslashes escape the next character
                    if i + 1 < len(text):
                        i += 1
                        next_char = text[i]
                        # Handle special escape sequences
                        if next_char == 'n':
                            current += '\n'
                        elif next_char == 't':
                            current += '\t'
                        elif next_char == 'r':
                            current += '\r'
                        else:
                            current += next_char
                    else:
                        current += char
            elif char == "'" and not in_double_quotes:
                # Single quote
                in_single_quotes = not in_single_quotes
            elif char == '"' and not in_single_quotes:
                # Double quote
                in_double_quotes = not in_double_quotes
            elif char == ' ' and not in_single_quotes and not in_double_quotes:
                # Space outside quotes - end current argument
                if current:
                    result.append(current)
                    current = ""
            else:
                # Regular character
                current += char
            
            i += 1
        
        # Add the last argument if there is one
        if current:
            result.append(current)
        
        return result
