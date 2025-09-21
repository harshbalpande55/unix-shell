"""
Command Parser Module

Handles parsing of shell commands and arguments with proper quoting support.
"""

import re
import readline
from typing import List, Tuple


class CommandParser:
    """Parses shell commands and arguments with quoting support."""
    
    @staticmethod
    def parse_command(input_line: str) -> Tuple[str, List[str]]:
        """
        Parse a command line into command and arguments with proper quoting and history expansion.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            Tuple of (command, arguments_list)
        """
        if not input_line.strip():
            return "", []
        
        # Expand history references first
        expanded_line = CommandParser._expand_history(input_line.strip())
        
        # Use regex to split by spaces while respecting quotes
        parts = CommandParser._split_with_quotes(expanded_line)
        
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
                        if next_char in ['"', '\\', '$', '`']:
                            # Escape these special characters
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
                        # For most characters, just append the character literally
                        # Only handle special cases for specific escape sequences
                        if next_char == '\\':
                            current += '\\'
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
    
    @staticmethod
    def _expand_history(input_line: str) -> str:
        """
        Expand history references in the input line.
        
        Args:
            input_line: Input line that may contain history references
            
        Returns:
            Expanded line with history references replaced
        """
        if not input_line.startswith('!'):
            return input_line
        
        # Handle !! (last command)
        if input_line == '!!':
            history_length = readline.get_current_history_length()
            if history_length > 0:
                last_command = readline.get_history_item(history_length)
                if last_command:
                    return last_command
            return input_line  # Return as-is if no history
        
        # Handle !N (command number N)
        if input_line.startswith('!') and len(input_line) > 1:
            try:
                # Extract the number after !
                number_str = input_line[1:]
                if number_str.isdigit():
                    command_number = int(number_str)
                    history_length = readline.get_current_history_length()
                    
                    if 1 <= command_number <= history_length:
                        history_command = readline.get_history_item(command_number)
                        if history_command:
                            return history_command
                    # If command number is out of range, return as-is
                    return input_line
            except (ValueError, IndexError):
                # If parsing fails, return as-is
                return input_line
        
        return input_line
