import sys


def main():
    # REPL (Read-Eval-Print Loop)
    while True:
        # Print prompt
        sys.stdout.write("$ ")
        sys.stdout.flush()
        
        # Read user input
        try:
            command = input()
        except EOFError:
            # Handle Ctrl+D (EOF)
            break
        
        # Skip empty commands
        if not command.strip():
            continue
        
        # Parse command and arguments
        parts = command.strip().split()
        cmd = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        # Handle exit command
        if cmd == "exit":
            if len(args) == 0:
                # No argument provided, exit with code 0
                sys.exit(0)
            elif len(args) == 1:
                # One argument provided, try to parse as integer
                try:
                    exit_code = int(args[0])
                    sys.exit(exit_code)
                except ValueError:
                    # Invalid argument, show error and continue
                    print(f"exit: {args[0]}: numeric argument required")
                    continue
            else:
                # Too many arguments, show error and continue
                print("exit: too many arguments")
                continue
        
        # For all other commands, treat as invalid
        print(f"{command}: command not found")


if __name__ == "__main__":
    main()
