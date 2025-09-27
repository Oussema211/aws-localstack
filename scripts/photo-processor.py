import boto3
import json
from PIL import Image
import io
import os
from datetime import datetime

print("🖼️ Starting Photo Processor (Lambda Simulation)...")

def process_photo(photo_key):
    """Simulate AWS Lambda function to process photos"""
    try:
        # Configure for LocalStack
        s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        sns = boto3.client(
            'sns',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        print(f"📥 Downloading photo: {photo_key}")
        
        # Download original photo
        response = s3.get_object(Bucket='input-photos-bucket', Key=photo_key)
        original_image = response['Body'].read()
        
        # Process image using PIL
        image = Image.open(io.BytesIO(original_image))
        
        print(f"🔄 Processing: {image.size[0]}x{image.size[1]} pixels")
        
        # Create thumbnail (200x200)
        thumbnail = image.copy()
        thumbnail.thumbnail((200, 200))
        
        # Convert thumbnail to bytes
        thumbnail_buffer = io.BytesIO()
        thumbnail.save(thumbnail_buffer, format='JPEG', quality=85)
        thumbnail_buffer.seek(0)
        
        # Create grayscale version
        grayscale = image.convert('L')
        grayscale_buffer = io.BytesIO()
        grayscale.save(grayscale_buffer, format='JPEG', quality=85)
        grayscale_buffer.seek(0)
        
        # Upload processed images
        thumbnail_key = f"thumbnails/thumb_{photo_key}"
        grayscale_key = f"grayscale/gray_{photo_key}"
        
        s3.upload_fileobj(thumbnail_buffer, 'output-photos-bucket', thumbnail_key)
        s3.upload_fileobj(grayscale_buffer, 'output-photos-bucket', grayscale_key)
        
        print(f"✅ Created thumbnail: {thumbnail_key}")
        print(f"✅ Created grayscale: {grayscale_key}")
        
        # Send SNS notification (simulated)
        try:
            sns.create_topic(Name='photo-processed-topic')
            sns.publish(
                TopicArn='arn:aws:sns:us-east-1:000000000000:photo-processed-topic',
                Message=json.dumps({
                    'original_photo': photo_key,
                    'processed_files': [thumbnail_key, grayscale_key],
                    'status': 'completed',
                    'timestamp': datetime.now().isoformat()
                }),
                Subject='Photo Processing Complete'
            )
            print("📢 Notification sent via SNS")
        except Exception as e:
            print(f"⚠️ SNS notification failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return False

def process_sqs_messages():
    """Process messages from SQS queue"""
    try:
        sqs = boto3.client(
            'sqs',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        queue_url = 'http://localhost:4566/000000000000/photo-processing-queue'
        
        # Receive messages from queue
        response = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=10,
            WaitTimeSeconds=5
        )
        
        if 'Messages' in response:
            print(f"📫 Processing {len(response['Messages'])} messages from queue...")
            
            for message in response['Messages']:
                message_body = json.loads(message['Body'])
                photo_key = message_body.get('photo_key')
                
                if photo_key:
                    print(f"\n🎯 Processing message for photo: {photo_key}")
                    
                    # Process the photo
                    if process_photo(photo_key):
                        # Delete message from queue after successful processing
                        sqs.delete_message(
                            QueueUrl=queue_url,
                            ReceiptHandle=message['ReceiptHandle']
                        )
                        print("✅ Message processed and deleted from queue")
                    else:
                        print("❌ Failed to process photo, message remains in queue")
                else:
                    print("⚠️ No photo_key found in message")
            
            return len(response['Messages'])
        else:
            print("📭 No messages in queue")
            return 0
            
    except Exception as e:
        print(f"❌ Queue processing failed: {e}")
        return 0

if __name__ == "__main__":
    print("=" * 60)
    print("🖼️ AWS PHOTO PROCESSING SYSTEM - LAMBDA SIMULATION")
    print("=" * 60)
    
    processed_count = process_sqs_messages()
    
    print("\n" + "=" * 60)
    if processed_count > 0:
        print(f"🎉 PROCESSING COMPLETE! Processed {processed_count} photos")
        print("📁 Check output-photos-bucket for results:")
        print("   - Thumbnails in 'thumbnails/' folder")
        print("   - Grayscale images in 'grayscale/' folder")
    else:
        print("💤 No photos to process. Upload some photos first!")
    
    print("=" * 60)