import boto3
import json
import os
from datetime import datetime
from PIL import Image, ImageDraw

print("📸 Starting Photo Upload Process...")

def setup_buckets():
    """Create the necessary S3 buckets"""
    try:
        s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        # Create buckets if they don't exist
        buckets_to_create = ['input-photos-bucket', 'output-photos-bucket']
        
        for bucket_name in buckets_to_create:
            try:
                s3.create_bucket(Bucket=bucket_name)
                print(f"✅ Created bucket: {bucket_name}")
            except Exception as e:
                if 'BucketAlreadyExists' in str(e) or 'BucketAlreadyOwnedByYou' in str(e):
                    print(f"📦 Bucket already exists: {bucket_name}")
                else:
                    print(f"⚠️ Could not create {bucket_name}: {e}")
        
        return True
    except Exception as e:
        print(f"❌ Bucket setup failed: {e}")
        return False

def create_sample_photo():
    """Create a sample photo for testing"""
    try:
        # Create a colorful sample image
        img = Image.new('RGB', (800, 600), color='blue')
        draw = ImageDraw.Draw(img)
        
        # Add some text and shapes
        draw.rectangle([100, 100, 700, 500], outline='white', width=3)
        draw.text((150, 200), "AWS LocalStack Test", fill='white', size=30)
        draw.text((150, 250), "Photo Processing System", fill='yellow', size=20)
        draw.text((150, 300), "Bucket: input-photos-bucket", fill='lightgreen', size=15)
        
        img.save('sample_photo.jpg')
        print("✅ Sample photo created: sample_photo.jpg")
        return True
    except Exception as e:
        print(f"❌ Could not create sample photo: {e}")
        return False

def upload_photo():
    """Upload photo to S3"""
    try:
        s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )

        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"photo_{timestamp}.jpg"
        
        # Upload to S3
        with open('sample_photo.jpg', 'rb') as file:
            s3.upload_fileobj(file, 'input-photos-bucket', filename)
        
        print(f"✅ Photo uploaded to S3: {filename}")
        
        # Verify upload by listing files
        response = s3.list_objects_v2(Bucket='input-photos-bucket')
        if 'Contents' in response:
            print("📁 Files in input-photos-bucket:")
            for obj in response['Contents']:
                print(f"   📄 {obj['Key']} (Size: {obj['Size']} bytes)")
        
        return filename
        
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return None

def send_sqs_message(photo_key):
    """Send message to SQS queue"""
    try:
        sqs = boto3.client(
            'sqs',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        # Create queue if it doesn't exist
        try:
            queue_response = sqs.create_queue(QueueName='photo-processing-queue')
            queue_url = queue_response['QueueUrl']
            print("✅ SQS queue created: photo-processing-queue")
        except Exception:
            # Queue probably already exists, get its URL
            queue_url = 'http://localhost:4566/000000000000/photo-processing-queue'
        
        # Send message
        message = {
            'photo_key': photo_key,
            'bucket': 'input-photos-bucket',
            'timestamp': datetime.now().isoformat(),
            'action': 'process_photo'
        }
        
        sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps(message)
        )
        
        print("✅ Message sent to SQS queue")
        return True
        
    except Exception as e:
        print(f"⚠️ SQS message failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    
    # Step 1: Setup buckets
    if not setup_buckets():
        print("❌ Cannot continue without buckets")
        exit(1)
    
    # Step 2: Create sample photo
    if not create_sample_photo():
        print("❌ Cannot continue without sample photo")
        exit(1)
    
    # Step 3: Upload photo
    photo_key = upload_photo()
    if not photo_key:
        print("❌ Upload failed")
        exit(1)
    
    # Step 4: Send to SQS
    send_sqs_message(photo_key)
    
    print("=" * 50)
    print("🎉 PROCESS COMPLETED SUCCESSFULLY!")
    print("\n📊 Next steps:")
    print("   1. Check S3: aws --endpoint-url=http://localhost:4566 s3 ls s3://input-photos-bucket/")
    print("   2. Check SQS: aws --endpoint-url=http://localhost:4566 sqs list-queues")
    print("   3. Run: python scripts\\test-services.py")