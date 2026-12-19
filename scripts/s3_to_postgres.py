import boto3
import json
import os
import psycopg2

from dotenv import load_dotenv
from botocore.exceptions import ClientError

load_dotenv()

# AWS configuration
s3 = boto3.client(
    "s3",
    region_name=os.getenv("AWS_REGION")
)

BUCKET = os.getenv("S3_BUCKET")
PREFIX = os.getenv("S3_PREFIX")

# PostgreSQL connection
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def transfer_data():

    conn = get_connection()

    successful = 0
    failed = 0

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ipl_matches (
                    id SERIAL PRIMARY KEY,
                    file_name TEXT UNIQUE NOT NULL,
                    match_data JSONB NOT NULL,
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

        conn.commit()

        paginator = s3.get_paginator("list_objects_v2")

        for page in paginator.paginate(
            Bucket=BUCKET,
            Prefix=PREFIX
        ):

            for obj in page.get("Contents", []):

                key = obj["Key"]

                if not key.endswith(".json"):
                    continue

                try:
                    response = s3.get_object(
                        Bucket=BUCKET,
                        Key=key
                    )

                    data = json.loads(
                        response["Body"].read()
                        .decode("utf-8")
                    )

                    with conn.cursor() as cursor:

                        cursor.execute("""
                            INSERT INTO ipl_matches
                            (file_name, match_data)
                            VALUES (%s, %s::jsonb)

                            ON CONFLICT (file_name)
                            DO UPDATE SET
                                match_data = EXCLUDED.match_data,
                                uploaded_at = CURRENT_TIMESTAMP;
                        """, (key, json.dumps(data)))

                    conn.commit()

                    successful += 1
                    print("Imported:", key)

                except (
                    ClientError,
                    json.JSONDecodeError,
                    psycopg2.Error,
                    UnicodeDecodeError
                ) as error:

                    conn.rollback()
                    failed += 1
                    print("Failed:", key, error)

    finally:
        conn.close()

    print("\n========== IMPORT SUMMARY ==========")
    print("Successful:", successful)
    print("Failed:", failed)


if __name__ == "__main__":
    try:
        transfer_data()
    except Exception as error:
        print("Pipeline Error:", error)
