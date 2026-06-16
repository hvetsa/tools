#!/usr/bin/env python3
"""
ClickSend Contacts Retrieval Program

Fetches all contacts from a ClickSend list and exports to JSON.
"""

import json
import sys
import argparse
from pathlib import Path
from tools.t_clicksend import ClickSend


def main():
    """Main entry point for the program."""
    parser = argparse.ArgumentParser(
        description="Fetch all contacts from a ClickSend list and save to JSON"
    )
    parser.add_argument(
        "api_key",
        help="ClickSend API key"
    )
    parser.add_argument(
        "list_id",
        type=int,
        help="ClickSend list ID"
    )
    parser.add_argument(
        "--output-dir",
        default="/tmp",
        help="Output directory (default: /tmp)"
    )
    
    args = parser.parse_args()
    
    try:
        print(f"Fetching contacts from ClickSend list {args.list_id}...")
        
        # Initialize ClickSend client and fetch contacts
        with ClickSend(api_key=args.api_key) as client:
            contacts = list(client.get_all_list_contacts(list_id=args.list_id))
        
        # Prepare output file
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / f"clicksend_contacts_{args.list_id}.json"
        
        # Write to JSON file
        with open(output_file, "w") as f:
            json.dump(contacts, f, indent=2)
        
        print(f"✓ Successfully fetched {len(contacts)} contacts")
        print(f"✓ Saved to {output_file}")
        
        return 0
        
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
