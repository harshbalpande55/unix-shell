"""
Main entry point for the Unix Shell.

This module provides the main entry point and uses the Shell class
to run the interactive shell.
"""

from app.shell import Shell


def main():
    """Main entry point for the shell."""
    shell = Shell()
    try:
        shell.run()
    finally:
        shell.save_history()


if __name__ == "__main__":
    main()
