import json
import boto3
from PIL import Image
import io
import os

# LocalStack endpoints
s3_client = boto3.client('s3', endpoint_url='http://localhost:4566')
sqs_client = boto3.client('sqs', endpoint_url='http://localhost:4566')
sns_client = boto3.client('sns', endpoint_url='http://localhost:4566')

def lambda_handler(event, context):
    """
    Process photos: resize and convert to thumbnail
    """
    try:
        # Process SQS messages
        for record in event['Records']:
            message = json.loads(record['body'])
            
            # Get photo details from S3 event
            bucket_name = message['Records'][0]['s3']['bucket']['name']
            key = message['Records'][0]['s3']['object']['key']
            
            print(f"Processing photo: {key}")
            
            # Download image from S3
            response = s3_client.get_object(Bucket=bucket_name, Key=key)
            image_data = response['Body'].read()
            
            # Process image (resize to thumbnail)
            image = Image.open(io.BytesIO(image_data))
            image.thumbnail((200, 200))
            
            # Convert to bytes
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='JPEG')
            output_buffer.seek(0)
            
            # Upload processed image to output bucket
            output_key = f"thumbnails/{key}"
            s3_client.put_object(
                Bucket='output-photos-bucket',
                Key=output_key,
                Body=output_buffer,
                ContentType='image/jpeg'
            )
            
            # Send SNS notification
            sns_client.publish(
                TopicArn='arn:aws:sns:us-east-1:000000000000:photo-processed-topic',
                Message=f'Photo {key} processed successfully! Thumbnail created: {output_key}',
                Subject='Photo Processing Complete'
            )
            
            print(f"Successfully processed {key}")
            
        return {'statusCode': 200, 'body': json.dumps('Processing completed')}
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {'statusCode': 500, 'body': json.dumps('Processing failed')}