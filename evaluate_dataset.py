
import json
from pathlib import Path


# Find the dataset file in the same folder
DATASET_PATH = Path(__file__).parent / "evaluation_dataset.jsonl"


# Allowed categories and urgency levels
ALLOWED_CATEGORIES = {
    "delivery",
    "payment",
    "product",
    "other"
}

ALLOWED_URGENCY = {
    "low",
    "medium",
    "high"
}


def load_dataset():

    dataset = []

    # Open the JSONL file
    with open(DATASET_PATH, "r", encoding="utf-8") as file:

        # Read the file one line at a time
        for line_number, line in enumerate(file, start=1):

            # Ignore empty lines
            if not line.strip():
                continue

            try:
                # Convert JSON text into a Python dictionary
                record = json.loads(line)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                )

            # Check required fields
            required_fields = {
                "id",
                "message",
                "expected_category",
                "expected_urgency",
                "reference_summary"
            }

            missing_fields = required_fields - record.keys()

            if missing_fields:
                raise ValueError(
                    f"Missing fields on line {line_number}: "
                    f"{missing_fields}"
                )

            # Check category
            if record["expected_category"] not in ALLOWED_CATEGORIES:
                raise ValueError(
                    f"Invalid category on line {line_number}"
                )

            # Check urgency
            if record["expected_urgency"] not in ALLOWED_URGENCY:
                raise ValueError(
                    f"Invalid urgency on line {line_number}"
                )

            # Check that text fields are not empty
            for field in [
                "message",
                "reference_summary"
            ]:
                if not isinstance(record[field], str) or not record[field].strip():
                    raise ValueError(
                        f"Empty or invalid {field} on line {line_number}"
                    )

            # Add the valid record to the dataset
            dataset.append(record)

    return dataset


# Run the dataset loader
if __name__ == "__main__":

    try:
        records = load_dataset()

        print("Dataset loaded successfully!")
        print("Number of test cases:", len(records))

        print("\nFirst test case:")
        print(records[0])

    except (ValueError, OSError, IndexError) as error:
        print("Dataset error:", error)
