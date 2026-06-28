#!/usr/bin/env python3
"""Test script to dump API response structure."""

import json
import sys
from pathlib import Path

from tools.t_clicksend import ClickSend

if len(sys.argv) < 3:
    print("Usage: test_api_response.py <username> <api_key> [list_id]")
    sys.exit(1)

username = sys.argv[1]
api_key = sys.argv[2]
list_id = int(sys.argv[3]) if len(sys.argv) > 3 else 3758185

with ClickSend(username=username, api_key=api_key) as client:
    response = client.get_list_contacts(list_id=list_id, page=1, limit=5)
    print("Full API Response:")
    print(json.dumps(response, indent=2, default=str))
