#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-16

Purpose: Tool for extracting and formatting keys from JSON data streams.

This script processes JSON data from standard input and extracts all keys
from the JSON structure (including nested objects and arrays). The extracted
keys are formatted according to Python constant naming conventions and
output as constant declarations suitable for use in key classes.
"""

import sys
import json
from pathlib import Path

# Add project root to Python path
project_root: Path = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


from disco2.jsktoolbox.systemtool import CommandLineParser


class KeysExtractor:
    """JSON key extraction and formatting utility.

    This class processes JSON data from standard input, extracts all unique keys
    from the JSON structure (including nested objects and arrays), and formats
    them as Python constant declarations suitable for key classes.

    The tool supports two extraction modes:
    - All keys: Extracts every key found in the JSON structure
    - Events only: Extracts only the values of "event" keys

    Extracted keys are formatted using camelCase to snake_case conversion rules
    and output as uppercase constant declarations.
    """

    def __init__(self) -> None:
        """Initialize the keys extractor with command line parser and storage."""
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
        self.cli_parser.configure_option(
            "s", "scan-type", 'Extract only "scanType" keys from JSON input.'
        )
        self.cli_parser.configure_option(
            "o",
            "scan-organic",
            'Extract only "scanType" keys from JSON input for organic scans.',
        )

    def run(self) -> None:
        """Execute the key extraction process based on command line arguments.

        Parses command line options and executes the appropriate extraction mode:
        - Help: Shows usage information and exits
        - Events: Extracts only event values from JSON
        - All: Extracts all keys from JSON structure
        - Default: Shows help if no valid option provided
        """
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
        # scan-type option
        elif self.cli_parser.has_option("scan-type"):
            self.extract_scan_type()
            self.dump()
        # scan-organic option
        elif self.cli_parser.has_option("scan-organic"):
            self.extract_scan_type_organic()
            self.dump()
        # all option
        elif self.cli_parser.has_option("all"):
            self.extract_all_keys()
            self.dump()
        else:
            self.cli_parser.help()
            sys.exit(1)

    def dump(self) -> None:
        """Output all extracted keys as formatted constant declarations.

        Sorts the extracted keys alphabetically and prints each one
        formatted as a Python constant declaration using the format_key method.
        """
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
        """Extract all unique keys from JSON input stream.

        Processes each line of JSON data from standard input and recursively
        extracts all keys from the JSON structure, including:
        - Top-level object keys
        - Nested object keys (up to 2 levels deep)
        - Keys from objects within arrays

        All extracted keys are stored in the internal keys dictionary for
        later formatting and output.

        ### Raises:
        * json.JSONDecodeError: When input contains invalid JSON data.
        * Exception: For other processing errors during key extraction.
        """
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
        """Extract event values from JSON input stream.

        Processes each line of JSON data from standard input and extracts
        the values of "event" keys. This is useful for extracting unique
        event type names from JSON log streams.

        The extracted event values are stored as keys in the internal
        dictionary for later formatting and output.

        ### Raises:
        * json.JSONDecodeError: When input contains invalid JSON data.
        * Exception: For other processing errors during event extraction.
        """
        try:
            for input_data in sys.stdin:
                json_data = json.loads(input_data)
                # print(json_data)

                for key in ["event"]:
                    value = json_data.get(key, None)
                    if value is not None:
                        self.keys_dict[value] = 1

        except json.JSONDecodeError:
            print("Error: Invalid JSON input.", file=sys.stderr)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)

    def extract_scan_type(self) -> None:
        """Extract scan type values from JSON input stream.

        Processes each line of JSON data from standard input and extracts
        the values of "scanType" keys. This is useful for extracting unique
        scan type names from JSON log streams.

        The extracted scan type values are stored as keys in the internal
        dictionary for later formatting and output.

        ### Raises:
        * json.JSONDecodeError: When input contains invalid JSON data.
        * Exception: For other processing errors during scan type extraction.
        """
        try:
            for input_data in sys.stdin:
                json_data = json.loads(input_data)

                if json_data.get("event") == "Scan":
                    value = json_data.get("ScanType", None)
                    if value is not None:
                        self.keys_dict[value] = 1

        except json.JSONDecodeError:
            print("Error: Invalid JSON input.", file=sys.stderr)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)

    def extract_scan_type_organic(self) -> None:
        """Extract scan type values from JSON input stream.

        Processes each line of JSON data from standard input and extracts
        the values of "scanType" keys. This is useful for extracting unique
        scan type names from JSON log streams.

        The extracted scan type values are stored as keys in the internal
        dictionary for later formatting and output.

        ### Raises:
        * json.JSONDecodeError: When input contains invalid JSON data.
        * Exception: For other processing errors during scan type extraction.
        """
        try:
            for input_data in sys.stdin:
                json_data = json.loads(input_data)

                if json_data.get("event") == "ScanOrganic":
                    value = json_data.get("ScanType", None)
                    if value is not None:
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
