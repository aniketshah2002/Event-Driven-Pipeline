import boto3
import json
import redis
import time
import os

# --- CONFIGURATION ---
# "localhost" allows us to run this script directly on your Mac.
# When we move to Docker later, we will override these with environment variables.
LOCALSTACK_ENDPOINT = os.getenv("LOCALSTACK_ENDPOINT", "http://localhost:4566")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
BUCKET_NAME = "raw-uploads"
QUEUE_NAME = "processing-queue"

# --- CLIENTS ---
s3 = boto3.client('s3', endpoint_url=LOCALSTACK_ENDPOINT, region_name="us-east-1",
                  aws_access_key_id="test", aws_secret_access_key="test")
sqs = boto3.client('sqs', endpoint_url=LOCALSTACK_ENDPOINT, region_name="us-east-1",
                  aws_access_key_id="test", aws_secret_access_key="test")
# Connect to Redis
r = redis.Redis(host=REDIS_HOST, port=6379, db=0)

def process_file_logic(file_content):
    """
    Requirement 3b: Perform a basic transformation or analysis.
    Simulation: We count words and create a 'preview' of the text.
    """
    # Simple logic: Count words
    word_count = len(file_content.split())
    
    # Simple logic: Reverse the first 20 characters (Just to show we changed it)
    preview = file_content[:50]
    
    return {
        "status": "processed",
        "analysis_timestamp": time.time(),
        "word_count": word_count,
        "content_preview": preview
    }

def main():
    print("Worker Service Started. Listening for SQS messages...")
    
    # Get Queue URL dynamically
    try:
        queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)['QueueUrl']
    except Exception as e:
        print(f"Error finding queue: {e}")
        return

    while True:
        # Requirement 3a: Continuous listening (Long Polling)
        try:
            response = sqs.receive_message(
                QueueUrl=queue_url,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=10 # Waits up to 10s for a message to arrive
            )

            if 'Messages' in response:
                msg = response['Messages'][0]
                receipt_handle = msg['ReceiptHandle']
                body = json.loads(msg['Body'])
                
                print(f"Received Job: {body['file_key']}")

                # 1. Fetch file from S3 (Requirement 3b)
                try:
                    s3_response = s3.get_object(Bucket=BUCKET_NAME, Key=body['file_key'])
                    content = s3_response['Body'].read().decode('utf-8')
                    
                    # 2. Process the data
                    result = process_file_logic(content)

                    # 3. Save to Redis (Requirement 4a: Fast Retrieval)
                    # We use the 'file_id' as the key so the API can find it later
                    redis_key = f"result:{body['file_id']}"
                    r.set(redis_key, json.dumps(result))
                    print(f"Processed & Cached to Redis: {redis_key}")

                    # 4. Delete message from Queue (Prevents re-processing)
                    sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=receipt_handle)
                    
                except Exception as e:
                    print(f"Error processing file content: {e}")
            
            else:
                # No messages? Just wait a bit and loop again.
                print("💤 No messages... waiting...")
                
        except Exception as e:
            print(f"Error in main loop: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()