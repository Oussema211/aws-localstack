import boto3

def verify_setup():
    print("🔍 Verifying LocalStack Setup...")
    print("=" * 40)
    
    config = {
        'endpoint_url': 'http://localhost:4566',
        'aws_access_key_id': 'test',
        'aws_secret_access_key': 'test',
        'region_name': 'us-east-1'
    }
    
    try:
        # Test S3
        s3 = boto3.client('s3', **config)
        buckets = s3.list_buckets()
        print("✅ S3 Service: WORKING")
        print(f"   📦 Buckets: {len(buckets['Buckets'])} found")
        for bucket in buckets['Buckets']:
            print(f"      - {bucket['Name']}")
            
            # List files in each bucket
            try:
                objects = s3.list_objects_v2(Bucket=bucket['Name'])
                if 'Contents' in objects:
                    for obj in objects['Contents']:
                        print(f"        📄 {obj['Key']}")
            except:
                pass
        
        # Test SQS
        sqs = boto3.client('sqs', **config)
        queues = sqs.list_queues()
        print("✅ SQS Service: WORKING")
        if 'QueueUrls' in queues:
            for queue_url in queues['QueueUrls']:
                print(f"   📫 Queue: {queue_url}")
        
        print("\n🎉 SETUP VERIFICATION COMPLETE!")
        print("💡 Your LocalStack environment is ready for the photo processing project!")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        print("💡 Make sure LocalStack is running: docker-compose up -d")

if __name__ == "__main__":
    verify_setup()