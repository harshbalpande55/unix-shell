"""
Redirection Parser Module

Handles parsing of shell redirection operators.
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class RedirectionInfo:
    """Information about a redirection operation."""
    type: str  # 'stdout', 'stderr', 'stdout_append', 'stderr_append'
    filename: str
    operator: str  # '>', '2>', '>>', '2>>'


class RedirectionParser:
    """Parses redirection operators from command arguments."""
    
    @staticmethod
    def parse_redirections(args: List[str]) -> Tuple[List[str], List[RedirectionInfo]]:
        """
        Parse redirection operators from arguments.
        
        Args:
            args: List of command arguments
            
        Returns:
            Tuple of (cleaned_args, redirection_info_list)
        """
        cleaned_args = []
        redirections = []
        i = 0
        
        while i < len(args):
            arg = args[i]
            
            # Check for redirection operators
            if arg == '>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stdout', args[i + 1], '>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: > without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '2>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stderr', args[i + 1], '2>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: 2> without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '>>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stdout_append', args[i + 1], '>>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: >> without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '2>>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stderr_append', args[i + 1], '2>>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: 2>> without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '1>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stdout', args[i + 1], '1>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: 1> without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '1>>':
                if i + 1 < len(args):
                    redirections.append(RedirectionInfo('stdout_append', args[i + 1], '1>>'))
                    i += 2  # Skip the filename
                else:
                    # Invalid: 1>> without filename
                    cleaned_args.append(arg)
                    i += 1
            elif arg == '2>&1':
                # Redirect stderr to stdout
                redirections.append(RedirectionInfo('stderr_to_stdout', '', '2>&1'))
                i += 1
            elif arg == '1>&2':
                # Redirect stdout to stderr
                redirections.append(RedirectionInfo('stdout_to_stderr', '', '1>&2'))
                i += 1
            else:
                # Regular argument
                cleaned_args.append(arg)
                i += 1
        
        return cleaned_args, redirections
