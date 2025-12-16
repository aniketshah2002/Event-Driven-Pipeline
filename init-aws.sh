#!/bin/bash
echo "Initializing LocalStack S3 and SQS..."

# Create the S3 Bucket
awslocal s3 mb s3://raw-uploads

# Create the SQS Queue
awslocal sqs create-queue --queue-name processing-queue

echo "LocalStack is ready!"