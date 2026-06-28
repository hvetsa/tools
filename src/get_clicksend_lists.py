#!/usr/bin/env python3

"""
ClickSend Lists Retrieval Program

Fetches all contact lists from ClickSend and exports to JSON.
"""

import argparse
import json
import sys
from pathlib import Path

from tools.t_clicksend import ClickSend


def main():
    """Main entry point for the program."""
    parser = argparse.ArgumentParser(
        description="Fetch all contact lists from ClickSend and save to JSON"
    )
    parser.add_argument("username", help="ClickSend username")
    parser.add_argument("api_key", help="ClickSend API key")
    parser.add_argument(
        "--output-dir", default="/tmp", help="Output directory (default: /tmp)"
    )

    args = parser.parse_args()

    try:
        print("Fetching all contact lists from ClickSend...")

        # Initialize ClickSend client and fetch lists
        with ClickSend(username=args.username, api_key=args.api_key) as client:
            lists = list(client.get_all_lists())

        # Prepare output file
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "clicksend_lists.json"

        # Write to JSON file
        with open(output_file, "w") as f:
            json.dump(lists, f, indent=2)

        print(f"✓ Successfully fetched {len(lists)} contact lists")
        print(f"✓ Saved to {output_file}")

        return 0

    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
