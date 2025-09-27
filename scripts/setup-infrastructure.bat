@echo off
echo Setting up AWS infrastructure with LocalStack...

:: Create S3 buckets
aws --endpoint-url=http://localhost:4566 s3 mb s3://input-photos-bucket
aws --endpoint-url=http://localhost:4566 s3 mb s3://output-photos-bucket

:: Create SQS queue
aws --endpoint-url=http://localhost:4566 sqs create-queue --queue-name photo-processing-queue

:: Create SNS topic
aws --endpoint-url=http://localhost:4566 sns create-topic --name photo-processed-topic

echo Infrastructure setup complete!
echo S3 Buckets: input-photos-bucket, output-photos-bucket
pause