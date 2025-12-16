import boto3
import uuid
import json
import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from botocore.exceptions import ClientError

app = FastAPI()

# --- CONFIGURATION ---
# We use "localhost" here because we are running this OUTSIDE docker for now (debugging mode).
# Later, when we dockerize, we will change this to "http://localstack:4566".
LOCALSTACK_ENDPOINT = os.getenv("LOCALSTACK_ENDPOINT", "http://localhost:4566")
BUCKET_NAME = "raw-uploads"
QUEUE_NAME = "processing-queue"

# --- AWS CLIENTS (Simulated via LocalStack) ---
s3 = boto3.client('s3', endpoint_url=LOCALSTACK_ENDPOINT, region_name="us-east-1",
                  aws_access_key_id="test", aws_secret_access_key="test")
sqs = boto3.client('sqs', endpoint_url=LOCALSTACK_ENDPOINT, region_name="us-east-1",
                  aws_access_key_id="test", aws_secret_access_key="test")

@app.on_event("startup")
async def startup_event():
    """Initialize Infrastructure: Create Bucket and Queue if they don't exist."""
    try:
        s3.create_bucket(Bucket=BUCKET_NAME)
        sqs.create_queue(QueueName=QUEUE_NAME)
        print("Connected to LocalStack S3 and SQS.")
    except Exception as e:
        print(f"Warning: Could not connect to LocalStack. Is it running? Error: {e}")

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Requirement 1a: Accept high-volume data/file uploads.
    Requirement 1b: Store uploaded data directly in Amazon S3.
    Requirement 2a: Publish a message to AWS SQS containing file metadata.
    """
    file_id = str(uuid.uuid4())
    file_key = f"{file_id}-{file.filename}"

    try:
        # 1. Upload file to S3
        s3.upload_fileobj(file.file, BUCKET_NAME, file_key)
        
        # 2. Get Queue URL
        queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)['QueueUrl']

        # 3. Publish Metadata to SQS (The "Event")
        message = {
            "file_key": file_key,
            "original_filename": file.filename,
            "file_id": file_id
        }
        sqs.send_message(QueueUrl=queue_url, MessageBody=json.dumps(message))

        # 4. Immediate Response (Decoupled processing)
        # Requirement 1c: Ensure the API responds immediately without heavy computation.
        return {
            "status": "queued",
            "message": "File accepted for processing.",
            "data": message
        }

    except ClientError as e:
        raise HTTPException(status_code=500, detail=f"AWS Error: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server Error: {e}")