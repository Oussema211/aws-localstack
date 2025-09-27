import boto3

def test_aws_services():
    """Test if LocalStack services are working"""
    
    # Configure for LocalStack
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
        print("✅ S3 Service working!")
        print("Buckets:", [b['Name'] for b in buckets['Buckets']])
        
        # Test SQS
        sqs = boto3.client('sqs', **config)
        queues = sqs.list_queues()
        print("✅ SQS Service working!")
        
        # Test SNS
        sns = boto3.client('sns', **config)
        topics = sns.list_topics()
        print("✅ SNS Service working!")
        
    except Exception as e:
        print(f"❌ Error testing services: {e}")

if __name__ == "__main__":
    test_aws_services()