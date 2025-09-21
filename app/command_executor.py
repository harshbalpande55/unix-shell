"""
Command Executor Module

Handles execution of both builtin and external commands.
"""

import subprocess
import sys
from typing import List, Optional

from .builtins import BuiltinRegistry
from .command_parser import CommandParser
from .redirection_parser import RedirectionParser, RedirectionInfo


class CommandExecutor:
    """Executes shell commands using Strategy pattern."""
    
    def __init__(self):
        self.builtin_registry = BuiltinRegistry()
        self.parser = CommandParser()
        self.redirection_parser = RedirectionParser()
    
    def execute(self, input_line: str) -> int:
        """
        Execute a command line.
        
        Args:
            input_line: Raw input line from user
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        if not input_line.strip():
            return 0
        
        command, args = self.parser.parse_command(input_line)
        
        # Parse redirections
        args, redirections = self.redirection_parser.parse_redirections(args)
        
        # Check if it's a builtin command
        if self.builtin_registry.is_builtin(command):
            builtin_cmd = self.builtin_registry.get_command(command)
            return self._execute_with_redirections(builtin_cmd.execute, args, redirections)
        
        # Handle external commands
        return self._execute_external_with_redirections(command, args, redirections)
    
    def execute_external_command(self, command: str, args: List[str]) -> int:
        """
        Execute an external command using subprocess.
        
        Args:
            command: Command name
            args: Command arguments
            
        Returns:
            Exit code from the external command
        """
        try:
            # Use subprocess to run the external command
            # Don't capture output so it displays in real-time
            result = subprocess.run([command] + args)
            return result.returncode
        except FileNotFoundError:
            print(f"{command}: command not found")
            return 127
        except PermissionError:
            print(f"{command}: Permission denied")
            return 126
        except Exception as e:
            print(f"Error executing {command}: {e}")
            return 1
    
    def _execute_with_redirections(self, execute_func, args: List[str], redirections: List[RedirectionInfo]) -> int:
        """Execute a function with redirections."""
        if not redirections:
            return execute_func(args)
        
        # For builtin commands, we need to capture output and redirect it
        import io
        import contextlib
        
        # Determine output streams
        stdout_file = None
        stderr_file = None
        stdout_append = False
        stderr_append = False
        
        for redir in redirections:
            if redir.type == 'stdout':
                stdout_file = redir.filename
            elif redir.type == 'stderr':
                stderr_file = redir.filename
            elif redir.type == 'stdout_append':
                stdout_file = redir.filename
                stdout_append = True
            elif redir.type == 'stderr_append':
                stderr_file = redir.filename
                stderr_append = True
            elif redir.type == 'stderr_to_stdout':
                # stderr will be redirected to stdout
                pass
            elif redir.type == 'stdout_to_stderr':
                # stdout will be redirected to stderr
                pass
        
        # Handle special redirections for builtins
        stderr_to_stdout = any(r.type == 'stderr_to_stdout' for r in redirections)
        stdout_to_stderr = any(r.type == 'stdout_to_stderr' for r in redirections)
        
        # Capture output
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        # Redirect stdout and stderr
        with contextlib.redirect_stdout(stdout_capture), contextlib.redirect_stderr(stderr_capture):
            exit_code = execute_func(args)
        
        # Handle special redirections
        if stderr_to_stdout:
            # Combine stderr into stdout
            combined_output = stdout_capture.getvalue() + stderr_capture.getvalue()
            if stdout_file:
                mode = 'a' if stdout_append else 'w'
                with open(stdout_file, mode) as f:
                    f.write(combined_output)
        elif stdout_to_stderr:
            # Send stdout to stderr file
            if stderr_file:
                mode = 'a' if stderr_append else 'w'
                with open(stderr_file, mode) as f:
                    f.write(stdout_capture.getvalue())
        else:
            # Normal redirection
            if stdout_file:
                mode = 'a' if stdout_append else 'w'
                with open(stdout_file, mode) as f:
                    f.write(stdout_capture.getvalue())
            else:
                # If stdout is not redirected, print to terminal
                stdout_output = stdout_capture.getvalue()
                if stdout_output:
                    print(stdout_output, end='')
            
            if stderr_file:
                mode = 'a' if stderr_append else 'w'
                with open(stderr_file, mode) as f:
                    f.write(stderr_capture.getvalue())
            else:
                # If stderr is not redirected, print to terminal (stderr)
                stderr_output = stderr_capture.getvalue()
                if stderr_output:
                    print(stderr_output, end='', file=sys.stderr)
        
        return exit_code
    
    def _execute_external_with_redirections(self, command: str, args: List[str], redirections: List[RedirectionInfo]) -> int:
        """Execute external command with redirections."""
        if not redirections:
            return self.execute_external_command(command, args)
        
        # Determine output streams
        stdout_file = None
        stderr_file = None
        stdout_append = False
        stderr_append = False
        
        for redir in redirections:
            if redir.type == 'stdout':
                stdout_file = redir.filename
            elif redir.type == 'stderr':
                stderr_file = redir.filename
            elif redir.type == 'stdout_append':
                stdout_file = redir.filename
                stdout_append = True
            elif redir.type == 'stderr_append':
                stderr_file = redir.filename
                stderr_append = True
            elif redir.type == 'stderr_to_stdout':
                # stderr will be redirected to stdout, handled in subprocess.run
                pass
            elif redir.type == 'stdout_to_stderr':
                # stdout will be redirected to stderr, handled in subprocess.run
                pass
        
        try:
            # Open files for redirection
            stdout_handle = None
            stderr_handle = None
            
            if stdout_file:
                mode = 'a' if stdout_append else 'w'
                stdout_handle = open(stdout_file, mode)
            
            if stderr_file:
                mode = 'a' if stderr_append else 'w'
                stderr_handle = open(stderr_file, mode)
            
            # Handle special redirections
            stderr_to_stdout = any(r.type == 'stderr_to_stdout' for r in redirections)
            stdout_to_stderr = any(r.type == 'stdout_to_stderr' for r in redirections)
            
            # Execute with redirections
            if stderr_to_stdout:
                # Redirect stderr to stdout
                result = subprocess.run(
                    [command] + args,
                    stdout=stdout_handle,
                    stderr=subprocess.STDOUT
                )
            elif stdout_to_stderr:
                # Redirect stdout to stderr
                result = subprocess.run(
                    [command] + args,
                    stdout=stderr_handle,
                    stderr=stderr_handle
                )
            else:
                result = subprocess.run(
                    [command] + args,
                    stdout=stdout_handle,
                    stderr=stderr_handle
                )
            
            # Close files
            if stdout_handle:
                stdout_handle.close()
            if stderr_handle:
                stderr_handle.close()
            
            return result.returncode
            
        except FileNotFoundError:
            print(f"{command}: command not found")
            return 127
        except PermissionError:
            print(f"{command}: Permission denied")
            return 126
        except Exception as e:
            print(f"Error executing {command}: {e}")
            return 1
