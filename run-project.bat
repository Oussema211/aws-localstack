@echo off
echo 🚀 AWS LocalStack Photo Processing System
echo ========================================
echo.

echo 📦 Starting LocalStack...
docker-compose up -d

echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak

echo 🔧 Running full demo...
python scripts\full-workflow.py

echo.
echo 📊 Verification:
aws --endpoint-url=http://localhost:4566 s3 ls s3://input-photos-bucket/
aws --endpoint-url=http://localhost:4566 s3 ls s3://output-photos-bucket/

echo.
echo 🎯 Demo complete! Check your processed photos.
pause