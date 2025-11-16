#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
keys_extractor.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 16.11.2025, 14:04:39

Purpose: class for extracting keys from json read from STDIN.
"""

import readline
import sys
import json
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


from disco2.jsktoolbox.systemtool import CommandLineParser


class KeysExtractor:
    """Class for extracting keys from JSON input.

    This class reads JSON data from standard input and extracts specified
    keys, outputting their values.

    ### Usage:
    ```python
    extractor = KeysExtractor(keys=["key1", "key2"])
    extractor.extract_and_print()
    ```

    ### Methods:
    - `extract_and_print()`: Reads JSON from stdin, extracts keys, and prints values.
    """

    def __init__(self) -> None:
        """Initialize with a list of keys to extract."""
        self.keys_dict = {}

        # Initialize command line parser
        self.cli_parser = CommandLineParser()
        self.cli_parser.configure_option("h", "help", "Show help message and exit.")
        self.cli_parser.configure_option(
            "a", "all", "Extract all keys from JSON input."
        )
        self.cli_parser.configure_option(
            "e", "events", 'Extract only "event" keys from JSON input.'
        )

    def run(self) -> None:
        """Run the key extraction process."""
        # parse cli arguments
        self.cli_parser.parse()
        # help option
        if self.cli_parser.get_option("help"):
            self.cli_parser.help()
            sys.exit(0)
        # events option
        if self.cli_parser.has_option("events"):
            self.extract_events()
            self.dump()
        elif self.cli_parser.has_option("all"):
            self.extract_all_keys()
            self.dump()
        else:
            self.cli_parser.help()
            sys.exit(1)

    def dump(self) -> None:
        """Dump all extracted keys."""
        for key in sorted(self.keys_dict.keys()):
            print(self.format_key(key))

    def format_key(self, key: str) -> str:
        """Format key according to specified rules and return as constant declaration.

        If 'key' contains uppercase letters, each uppercase letter from index [2]
        onwards should be preceded by '_' character, provided that:
        - The preceding character is not '_'
        - The preceding character is a lowercase letter

        For consecutive uppercase letters, insert '_' before the last uppercase
        letter in the sequence if it's followed by a lowercase letter.

        ### Arguments:
        * key: str - The key string to format.

        ### Returns:
        str - The formatted key as constant declaration in format: 'RESULT: str = "key"'
        """
        if not key or len(key) < 3:
            result = key
        elif not any(c.isupper() for c in key):
            result = key
        else:
            result = key[:2]  # Keep first two characters unchanged

            for i in range(2, len(key)):
                char = key[i]
                prev_char = key[i - 1]

                # Handle consecutive uppercase letters
                if char.isupper() and prev_char.isupper():
                    # Check if next character is lowercase (end of uppercase sequence)
                    if i + 1 < len(key) and key[i + 1].islower():
                        result += "_" + char
                    else:
                        result += char
                # Handle single uppercase after lowercase
                elif char.isupper() and prev_char.islower():
                    result += "_" + char
                else:
                    result += char

        return f'    {result.upper()}: str = "{key}"'

    def extract_all_keys(self) -> None:
        """Extract all keys from JSON input and print their values."""
        try:
            for input_data in sys.stdin:
                json_data = json.loads(input_data)

                for key, value in json_data.items():
                    self.keys_dict[key] = 1
                    if isinstance(value, dict):
                        for subkey, subvalue in value.items():
                            self.keys_dict[subkey] = 1
                            if isinstance(subvalue, dict):
                                for subsubkey, subsubvalue in subvalue.items():
                                    self.keys_dict[subsubkey] = 1
                    elif isinstance(value, list):
                        for index, item in enumerate(value):
                            if isinstance(item, dict):
                                for subkey, subvalue in item.items():
                                    self.keys_dict[subkey] = 1

        except json.JSONDecodeError:
            print("Error: Invalid JSON input.", file=sys.stderr)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)

    def extract_events(self) -> None:
        """Extract specified keys from JSON input and print their values."""
        try:
            for input_data in sys.stdin:
                json_data = json.loads(input_data)
                # print(json_data)

                for key in ["event"]:
                    value = json_data.get(key, None)
                    self.keys_dict[value] = 1

        except json.JSONDecodeError:
            print("Error: Invalid JSON input.", file=sys.stderr)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)


# #[Main Execution]###########################################################
if __name__ == "__main__":
    extractor = KeysExtractor()
    extractor.run()
    extractor.dump()
    sys.exit(0)

# #[EOF]#######################################################################
