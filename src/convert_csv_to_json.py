#!/usr/bin/env python3

"""
CSV to JSON Converter

Converts a CSV file to JSON format.
"""

import argparse
import csv
import json
import sys
from pathlib import Path


def main():
    """Main entry point for the program."""
    parser = argparse.ArgumentParser(description="Convert a CSV file to JSON format")
    parser.add_argument("input_csv", help="Path to input CSV file")
    parser.add_argument("output_json", help="Path to output JSON file")

    args = parser.parse_args()

    try:
        input_file = Path(args.input_csv)
        output_file = Path(args.output_json)

        # Verify input file exists
        if not input_file.exists():
            print(f"✗ Error: Input file not found: {input_file}", file=sys.stderr)
            return 1

        print(f"Reading CSV file: {input_file}...")

        # Read CSV and convert to JSON
        data = []
        with open(input_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)

        # Ensure output directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Write to JSON file
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        print(f"✓ Successfully converted {len(data)} rows")
        print(f"✓ Saved to {output_file}")

        return 0

    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
