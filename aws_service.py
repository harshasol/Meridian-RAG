from io import BytesIO
from docx import Document
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError, PartialCredentialsError


def create_s3_client():
    session_kwargs = {}
    profile_name = os.getenv("AWS_PROFILE")
    region_name = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION")

    if profile_name:
        session_kwargs["profile_name"] = profile_name
    if region_name:
        session_kwargs["region_name"] = region_name

    session = boto3.Session(**session_kwargs)

    s3_kwargs = {}
    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    session_token = os.getenv("AWS_SESSION_TOKEN")

    if access_key and secret_key:
        s3_kwargs["aws_access_key_id"] = access_key
        s3_kwargs["aws_secret_access_key"] = secret_key
        if session_token:
            s3_kwargs["aws_session_token"] = session_token

    return session.client("s3", **s3_kwargs)


def read_file_from_s3(bucket_name, file_key):
    s3 = create_s3_client()
    try:
        response = s3.get_object(Bucket=bucket_name, Key=file_key)
        file_bytes = response["Body"].read()

        document = Document(BytesIO(file_bytes))
        text = "\n".join([para.text for para in document.paragraphs])

        return text
    except (NoCredentialsError, PartialCredentialsError) as exc:
        raise RuntimeError(
            "AWS credentials not found. Configure one of the following before running:\n"
            "1) AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY (and optional AWS_SESSION_TOKEN) in .env\n"
            "2) AWS_PROFILE in .env pointing to credentials in ~/.aws/credentials\n"
            "3) IAM role credentials (if running on AWS infrastructure)."
        ) from exc
    except ClientError as exc:
        raise RuntimeError(f"Failed to read s3://{bucket_name}/{file_key}: {exc}") from exc