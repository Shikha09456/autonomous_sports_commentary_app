
import boto3
from pathlib import Path
from botocore.exceptions import ClientError

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "raw" / "ipl_json"

# AWS configuration
BUCKET_NAME = "sports-commentary-data"
REGION = "ap-south-1"

S3_PREFIX = "raw/ipl/matches"

# Connect to AWS
s3 = boto3.client(
    "s3",
    region_name=REGION
)


def upload_files():

    json_files = list(DATA_DIR.rglob("*.json"))

    print("Total files:", len(json_files))

    successful = 0
    failed = 0

    for file_path in json_files:

        try:
            # Preserve relative folder structure
            relative_path = file_path.relative_to(DATA_DIR)

            s3_key = f"{S3_PREFIX}/{relative_path.as_posix()}"

            s3.upload_file(
                str(file_path),
                BUCKET_NAME,
                s3_key,
                ExtraArgs={
                    "ContentType": "application/json"
                }
            )

            successful += 1

            print(f"Uploaded: {file_path.name}")

        except (ClientError, OSError) as error:

            failed += 1
            print(f"Failed: {file_path.name}: {error}")

    print("\n========== UPLOAD SUMMARY ==========")
    print("Successful:", successful)
    print("Failed:", failed)


if __name__ == "__main__":
    upload_files()
