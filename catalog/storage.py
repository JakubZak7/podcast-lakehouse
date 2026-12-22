import os
import boto3

from botocore.exceptions import ClientError

RAW_BUCKET = "raw"

def get_client():
    return boto3.client(
        "s3",
        endpoint_url=f"http://localhost:{os.environ.get('S3_API_PORT', '9000')}",
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name="us-east-1",
    )

def ensure_bucket(client, name):
    try:
        client.head_bucket(Bucket=name)
    except ClientError:
        client.create_bucket(Bucket=name)


def save_raw(key, content):
    client = get_client()
    ensure_bucket(client, RAW_BUCKET)
    client.put_object(Bucket=RAW_BUCKET, Key=key, Body=content)