#!/usr/bin/env python3
"""
Script to join registrations data with gothram information.
Creates a report with Member ID, Registration ID, First Name, Last Name,
Selected Category, Payment Status, and Gothram columns.
"""

import os

import pandas as pd

# Get the workspace directory (parent of src directory)
script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# File paths
registrations_file = os.path.join(
    script_dir,
    "id_gothram/8GC-Registrations-18June2026-Other Committees.xlsx - Worksheet.csv",
)
members_file = os.path.join(script_dir, "id_gothram/members_with_id_gothram.csv")
output_file = os.path.join(script_dir, "id_gothram/Report for Swarnagiti Temple.csv")

print(f"Reading registrations from: {registrations_file}")
print(f"Reading members from: {members_file}")
print(f"Output will be saved to: {output_file}")

# Read the CSV files
try:
    registrations_df = pd.read_csv(registrations_file)
    members_df = pd.read_csv(members_file)
    print(f"\nRegistrations loaded: {len(registrations_df)} rows")
    print(f"Members loaded: {len(members_df)} rows")
except Exception as e:
    print(f"Error reading files: {e}")
    exit(1)

# Create a mapping of member_id to gothram from members file
gothram_map = {}
for idx, row in members_df.iterrows():
    member_id = row["member_id"]
    gothram = row["gothram"]
    # Store the first gothram found for each member_id (in case of duplicates)
    if member_id not in gothram_map:
        gothram_map[member_id] = gothram

print(f"\nGothram mappings created: {len(gothram_map)} unique members")

# Select required columns from registrations
output_columns = [
    "Member ID",
    "Registration ID",
    "First Name",
    "Last Name",
    "Display Name",
    "Spouse Name",
    "Family Details",
    "Selected Category",
    "Mobile",
]

# Create output dataframe with selected columns
output_df = registrations_df[output_columns].copy()

# Add gothram column by mapping Member ID
output_df["Gothram"] = output_df["Member ID"].map(lambda x: gothram_map.get(x, ""))

print(f"\nGothram column added to {len(output_df)} rows")

# Save to CSV file
try:
    output_df.to_csv(output_file, index=False)
    print(f"\nReport saved successfully to: {output_file}")
    print(f"Total rows in report: {len(output_df)}")

    # Show sample of the output
    print("\nFirst 5 rows of the report:")
    print(output_df.head())
except Exception as e:
    print(f"Error saving output file: {e}")
    exit(1)
