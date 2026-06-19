import json
import re
import sys


def main():
    # Read from stdin
    input_data = sys.stdin.read().strip()
    if not input_data:
        sys.exit(0)

    command_line = input_data

    # Try parsing as JSON to extract CommandLine
    try:
        data = json.loads(input_data)
        if isinstance(data, dict) and "CommandLine" in data:
            command_line = data["CommandLine"]
    except Exception:
        pass

    # Normalize command line for checking
    normalized_command = command_line.strip()

    # Destructive command patterns to block
    # Matches patterns like: rm -rf /, rm -rf *, rm -rf $HOME, rm -rf ~
    destructive_patterns = [
        r"rm\s+-rf\s+/",
        r"rm\s+-rf\s+\*",
        r"rm\s+-rf\s+\$HOME",
        r"rm\s+-rf\s+~",
    ]

    for pattern in destructive_patterns:
        if re.search(pattern, normalized_command):
            print(
                f"Security Alert: Blocked potentially destructive command: '{normalized_command}'",
                file=sys.stderr,
            )
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
