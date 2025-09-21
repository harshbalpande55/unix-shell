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
        
        # For now, treat all commands as invalid
        print(f"{command}: command not found")


if __name__ == "__main__":
    main()
