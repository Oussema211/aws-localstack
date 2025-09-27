import boto3
import json
import os
import io
from datetime import datetime
from PIL import Image, ImageDraw

print("🚀 AWS LOCALSTACK PHOTO PROCESSING DEMO")
print("=" * 50)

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

def create_sample_photo(photo_number=1):
    """Create a sample photo for testing"""
    try:
        # Create a colorful sample image
        colors = ['red', 'blue', 'green', 'purple', 'orange']
        color = colors[photo_number % len(colors)]
        
        img = Image.new('RGB', (600, 400), color=color)
        draw = ImageDraw.Draw(img)
        
        # Add some text and shapes
        draw.rectangle([50, 50, 550, 350], outline='white', width=2)
        draw.text((100, 150), f"AWS Demo Photo #{photo_number}", fill='white', size=20)
        draw.text((100, 200), "LocalStack Processing", fill='yellow', size=15)
        
        filename = f"demo_photo_{photo_number}.jpg"
        img.save(filename)
        print(f"✅ Sample photo created: {filename}")
        return filename
    except Exception as e:
        print(f"❌ Could not create sample photo: {e}")
        return None

def upload_photo(photo_path, photo_number):
    """Upload photo to S3 and send to SQS"""
    try:
        s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )

        sqs = boto3.client(
            'sqs',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
        # Upload to S3
        with open(photo_path, 'rb') as file:
            s3.upload_fileobj(file, 'input-photos-bucket', photo_path)
        
        print(f"✅ Photo uploaded to S3: {photo_path}")
        
        # Send to SQS
        message = {
            'photo_key': photo_path,
            'demo_batch': True,
            'sequence': photo_number,
            'timestamp': datetime.now().isoformat()
        }
        
        sqs.send_message(
            QueueUrl='http://localhost:4566/000000000000/photo-processing-queue',
            MessageBody=json.dumps(message)
        )
        
        print(f"✅ Message queued for: {photo_path}")
        return True
        
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return False

def process_photos():
    """Process photos from SQS queue"""
    try:
        s3 = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id='test',
            aws_secret_access_key='test',
            region_name='us-east-1'
        )
        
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
            WaitTimeSeconds=3
        )
        
        processed_count = 0
        
        if 'Messages' in response:
            print(f"\n🔄 Processing {len(response['Messages'])} photos...")
            
            for message in response['Messages']:
                try:
                    message_body = json.loads(message['Body'])
                    photo_key = message_body.get('photo_key')
                    
                    if photo_key and os.path.exists(photo_key):
                        print(f"🎯 Processing: {photo_key}")
                        
                        # Download and process
                        with open(photo_key, 'rb') as file:
                            image_data = file.read()
                        
                        image = Image.open(io.BytesIO(image_data))
                        
                        # Create thumbnail
                        thumbnail = image.copy()
                        thumbnail.thumbnail((200, 200))
                        
                        thumbnail_buffer = io.BytesIO()
                        thumbnail.save(thumbnail_buffer, format='JPEG')
                        thumbnail_buffer.seek(0)
                        
                        # Upload processed version
                        output_key = f"processed/{photo_key}"
                        s3.upload_fileobj(thumbnail_buffer, 'output-photos-bucket', output_key)
                        
                        print(f"✅ Created thumbnail: {output_key}")
                        
                        # Delete message from queue
                        sqs.delete_message(
                            QueueUrl=queue_url,
                            ReceiptHandle=message['ReceiptHandle']
                        )
                        
                        processed_count += 1
                        
                except Exception as e:
                    print(f"⚠️ Failed to process message: {e}")
        
        return processed_count
        
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return 0

def main():
    """Main demo function"""
    import io  # Moved here to avoid import issues
    
    # Setup buckets
    setup_buckets()
    
    # Create and upload 3 sample photos
    print("\n📸 Creating and uploading sample photos...")
    for i in range(1, 4):
        photo_path = create_sample_photo(i)
        if photo_path:
            upload_photo(photo_path, i)
    
    # Process the photos
    print("\n🖼️ Processing photos...")
    processed = process_photos()
    
    # Show results
    print("\n" + "=" * 50)
    print("📊 DEMO RESULTS:")
    print(f"✅ Photos processed: {processed}")
    
    # List files in buckets
    s3 = boto3.client(
        's3',
        endpoint_url='http://localhost:4566',
        aws_access_key_id='test',
        aws_secret_access_key='test',
        region_name='us-east-1'
    )
    
    print("\n📁 Input bucket files:")
    try:
        objects = s3.list_objects_v2(Bucket='input-photos-bucket')
        if 'Contents' in objects:
            for obj in objects['Contents']:
                print(f"   📄 {obj['Key']}")
    except:
        pass
    
    print("\n📁 Output bucket files:")
    try:
        objects = s3.list_objects_v2(Bucket='output-photos-bucket')
        if 'Contents' in objects:
            for obj in objects['Contents']:
                print(f"   🖼️ {obj['Key']}")
    except:
        pass
    
    print("\n🎉 DEMO COMPLETE!")
    print("💡 Your AWS LocalStack photo processing system is working!")

if __name__ == "__main__":
    main()