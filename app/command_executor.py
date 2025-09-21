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
from .pipeline_parser import PipelineParser


class CommandExecutor:
    """Executes shell commands using Strategy pattern."""
    
    def __init__(self):
        self.builtin_registry = BuiltinRegistry()
        self.parser = CommandParser()
        self.redirection_parser = RedirectionParser()
        self.pipeline_parser = PipelineParser()
    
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
        
        # Check if this is a pipeline
        if '|' in input_line:
            return self._execute_pipeline(input_line)
        
        command, args = self.parser.parse_command(input_line)
        
        # Parse redirections
        args, redirections = self.redirection_parser.parse_redirections(args)
        
        # Check if it's a builtin command
        if self.builtin_registry.is_builtin(command):
            builtin_cmd = self.builtin_registry.get_command(command)
            return self._execute_with_redirections(lambda a: builtin_cmd.execute(a, None), args, redirections)
        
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

    def _execute_pipeline(self, input_line: str) -> int:
        """
        Execute a pipeline of commands.
        
        Args:
            input_line: Raw input line containing pipeline
            
        Returns:
            Exit code of the last command in the pipeline
        """
        # Parse the pipeline
        pipeline_commands = self.pipeline_parser.parse_pipeline(input_line)
        
        if not pipeline_commands:
            return 0
        
        if len(pipeline_commands) == 1:
            # Single command, execute normally
            command, args = pipeline_commands[0]
            return self.execute(f"{command} {' '.join(args)}")
        
        # Multiple commands in pipeline
        return self._execute_pipeline_commands(pipeline_commands)
    
    def _execute_pipeline_commands(self, pipeline_commands: List[tuple]) -> int:
        """
        Execute multiple commands in a pipeline.
        
        Args:
            pipeline_commands: List of (command, args) tuples
            
        Returns:
            Exit code of the last command
        """
        processes = []
        
        try:
            # Execute each command in the pipeline
            for i, (command, args) in enumerate(pipeline_commands):
                # Determine input and output pipes
                stdin = processes[i-1].stdout if i > 0 else None
                stdout = subprocess.PIPE if i < len(pipeline_commands) - 1 else None
                
                # Check if it's a builtin command
                if self.builtin_registry.is_builtin(command):
                    # For builtin commands, we need to handle them differently
                    # since they can't be executed with subprocess
                    builtin_cmd = self.builtin_registry.get_command(command)
                    
                    # Read input from stdin if available
                    input_data = ""
                    if stdin:
                        input_data = stdin.read()
                        stdin.close()
                    
                    # If this is not the last command, we need to capture output
                    if i < len(pipeline_commands) - 1:
                        # Execute builtin command and capture output
                        import io
                        import contextlib
                        from io import StringIO
                        
                        # Capture stdout
                        stdout_capture = StringIO()
                        with contextlib.redirect_stdout(stdout_capture):
                            exit_code = builtin_cmd.execute(args, input_data)
                        
                        # Get the captured output
                        output = stdout_capture.getvalue()
                        
                        # Create a pipe to pass output to next command
                        import os
                        read_fd, write_fd = os.pipe()
                        read_pipe = os.fdopen(read_fd, 'r')
                        write_pipe = os.fdopen(write_fd, 'w')
                        
                        # Write output to the pipe
                        write_pipe.write(output)
                        write_pipe.close()
                        
                        # Create a mock process object
                        class MockProcess:
                            def __init__(self, read_pipe, exit_code):
                                self.stdout = read_pipe
                                self._exit_code = exit_code
                            
                            def wait(self):
                                return self._exit_code
                        
                        mock_process = MockProcess(read_pipe, exit_code)
                        processes.append(mock_process)
                    else:
                        # Last command in pipeline - execute normally
                        exit_code = builtin_cmd.execute(args, input_data)
                        return exit_code
                else:
                    # External command
                    try:
                        process = subprocess.Popen(
                            [command] + args,
                            stdin=stdin,
                            stdout=stdout,
                            stderr=subprocess.PIPE,
                            text=True
                        )
                        processes.append(process)
                    except FileNotFoundError:
                        print(f"{command}: command not found")
                        return 127
                    except Exception as e:
                        print(f"Error executing {command}: {e}")
                        return 1
            
            # Wait for all processes to complete
            exit_codes = []
            for process in processes:
                exit_code = process.wait()
                exit_codes.append(exit_code)
            
            # Return the exit code of the last command
            return exit_codes[-1] if exit_codes else 0
            
        except Exception as e:
            print(f"Error executing pipeline: {e}")
            return 1
    
    def _execute_builtin_in_pipeline(self, builtin_cmd, args: List[str], stdin) -> int:
        """
        Execute a builtin command in a pipeline (as the last command).
        
        Args:
            builtin_cmd: Builtin command instance
            args: Command arguments
            stdin: Input pipe from previous command
            
        Returns:
            Exit code
        """
        try:
            # Read input from stdin if available
            input_data = ""
            if stdin:
                input_data = stdin.read()
                stdin.close()
            
            # Execute the builtin command with stdin input
            return builtin_cmd.execute(args, input_data)
            
        except Exception as e:
            print(f"Error executing builtin in pipeline: {e}")
            return 1
