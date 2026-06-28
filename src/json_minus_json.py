#!/usr/bin/env python3

"""
JSON Set Difference

Compares two JSON files and returns entries from the first that are not in the second.
Useful for finding differences between datasets.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List


def json_to_comparable(obj: Any) -> str:
    """
    Convert a JSON object to a comparable string representation.

    Args:
        obj: Any JSON-serializable object

    Returns:
        str: JSON string with sorted keys for consistent comparison
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def find_difference(list1: List[Any], list2: List[Any]) -> List[Any]:
    """
    Find entries in list1 that are not in list2.

    Args:
        list1: First list of items
        list2: Second list of items

    Returns:
        List of items from list1 not found in list2
    """
    # Convert list2 to comparable strings for efficient lookup
    list2_comparable = set(json_to_comparable(item) for item in list2)

    # Find items in list1 not in list2
    difference = []
    for item in list1:
        if json_to_comparable(item) not in list2_comparable:
            difference.append(item)

    return difference


def main():
    """Main entry point for the program."""
    parser = argparse.ArgumentParser(
        description="Find entries in first JSON file that are not in the second JSON file"
    )
    parser.add_argument("json1", help="First JSON file (array of objects)")
    parser.add_argument("json2", help="Second JSON file (array of objects)")
    parser.add_argument("result", help="Output JSON file for the difference")

    args = parser.parse_args()

    try:
        json1_file = Path(args.json1)
        json2_file = Path(args.json2)
        result_file = Path(args.result)

        # Verify input files exist
        if not json1_file.exists():
            print(f"✗ Error: First JSON file not found: {json1_file}", file=sys.stderr)
            return 1

        if not json2_file.exists():
            print(f"✗ Error: Second JSON file not found: {json2_file}", file=sys.stderr)
            return 1

        print(f"Reading first JSON file: {json1_file}...")
        with open(json1_file, "r", encoding="utf-8") as f:
            data1 = json.load(f)

        print(f"Reading second JSON file: {json2_file}...")
        with open(json2_file, "r", encoding="utf-8") as f:
            data2 = json.load(f)

        # Ensure both are lists
        if not isinstance(data1, list):
            print(
                f"✗ Error: First JSON file does not contain an array", file=sys.stderr
            )
            return 1

        if not isinstance(data2, list):
            print(
                f"✗ Error: Second JSON file does not contain an array", file=sys.stderr
            )
            return 1

        print(
            f"Comparing {len(data1)} entries in first file against {len(data2)} entries in second file..."
        )

        # Find the difference
        difference = find_difference(data1, data2)

        # Ensure output directory exists
        result_file.parent.mkdir(parents=True, exist_ok=True)

        # Write to result JSON file
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(difference, f, indent=2)

        print(f"✓ Found {len(difference)} entries in first file not in second")
        print(f"✓ Saved to {result_file}")

        return 0

    except json.JSONDecodeError as e:
        print(f"✗ Error: Invalid JSON format - {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
