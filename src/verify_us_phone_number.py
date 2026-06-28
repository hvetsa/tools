import pandas as pd
import phonenumbers
from phonenumbers import NumberParseException


def validate_and_format_phone(phone_str):
    """
    Validate if a phone number is a valid US number and return formatted version.

    Args:
        phone_str: Phone number string to validate

    Returns:
        Tuple of (is_valid, formatted_number)
    """
    if not phone_str or pd.isna(phone_str):
        return "No", ""

    try:
        # Parse the phone number with US as default region
        parsed_number = phonenumbers.parse(str(phone_str), "US")

        # Check if it's a valid number
        if phonenumbers.is_valid_number(parsed_number):
            # Format in INTERNATIONAL format (e.g., +1 555-123-4567)
            formatted = phonenumbers.format_number(
                parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL
            )
            return "Yes", formatted
        else:
            return "No", ""

    except NumberParseException:
        return "No", ""
    except Exception as e:
        print(f"Error processing '{phone_str}': {e}")
        return "No", ""


def main():
    input_file = "/Users/harivehvetsatsa/Downloads/member_export_eedu_jodu.csv"
    output_file = "/Users/harivehvetsatsa/Downloads/member_export_eedu_jodu_verifiedPhonenumber.csv"

    try:
        # Read the CSV file
        print(f"Reading CSV file: {input_file}")
        df = pd.read_csv(input_file)

        # Verify the 'Sanitized Phone' column exists
        if "Sanitized Phone" not in df.columns:
            print(f"Error: 'Sanitized Phone' column not found in CSV")
            print(f"Available columns: {df.columns.tolist()}")
            return

        # Initialize new columns
        df["Is valid US number"] = ""
        df["official format phone number"] = ""

        # Process each phone number
        print("Validating phone numbers...")
        for idx, row in df.iterrows():
            phone = row["Sanitized Phone"]
            is_valid, formatted = validate_and_format_phone(phone)
            df.at[idx, "Is valid US number"] = is_valid
            df.at[idx, "official format phone number"] = formatted

            if (idx + 1) % 100 == 0:
                print(f"  Processed {idx + 1} rows...")

        # Save the result
        print(f"Saving results to: {output_file}")
        df.to_csv(output_file, index=False)

        # Print summary statistics
        valid_count = (df["Is valid US number"] == "Yes").sum()
        total_count = len(df)
        print(f"\nValidation complete!")
        print(f"Total records: {total_count}")
        print(f"Valid US numbers: {valid_count}")
        print(f"Invalid numbers: {total_count - valid_count}")
        print(f"\nResults saved to: {output_file}")

    except FileNotFoundError:
        print(f"Error: Input file not found at {input_file}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
