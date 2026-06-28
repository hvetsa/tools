#!/usr/bin/env python3

"""
JSON to CSV Converter

Converts a JSON file (array of objects) to CSV format.
"""

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, List, Set


def get_all_keys(data: List[dict]) -> List[str]:
    """
    Extract all unique keys from a list of dictionaries.

    Args:
        data: List of dictionaries

    Returns:
        List of all unique keys in order of first appearance
    """
    all_keys: Set[str] = set()
    keys_ordered = []

    for item in data:
        for key in item.keys():
            if key not in all_keys:
                all_keys.add(key)
                keys_ordered.append(key)

    return keys_ordered


def main():
    """Main entry point for the program."""
    parser = argparse.ArgumentParser(
        description="Convert a JSON file (array of objects) to CSV format"
    )
    parser.add_argument(
        "input_json", help="Path to input JSON file (must contain an array of objects)"
    )
    parser.add_argument("output_csv", help="Path to output CSV file")

    args = parser.parse_args()

    try:
        input_file = Path(args.input_json)
        output_file = Path(args.output_csv)

        # Verify input file exists
        if not input_file.exists():
            print(f"✗ Error: Input file not found: {input_file}", file=sys.stderr)
            return 1

        print(f"Reading JSON file: {input_file}...")

        # Read JSON file
        with open(input_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Verify it's a list
        if not isinstance(data, list):
            print(f"✗ Error: JSON file does not contain an array", file=sys.stderr)
            return 1

        if len(data) == 0:
            print(f"✗ Error: JSON array is empty", file=sys.stderr)
            return 1

        # Verify all items are dictionaries
        if not all(isinstance(item, dict) for item in data):
            print(f"✗ Error: Not all items in JSON array are objects", file=sys.stderr)
            return 1

        # Get all unique keys
        fieldnames = get_all_keys(data)

        # Ensure output directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Write to CSV file
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

        print(f"✓ Successfully converted {len(data)} rows")
        print(f"✓ Columns: {len(fieldnames)}")
        print(f"✓ Saved to {output_file}")

        return 0

    except json.JSONDecodeError as e:
        print(f"✗ Error: Invalid JSON format - {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
