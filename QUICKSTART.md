# Quick Start Guide

Get the Audit & Compliance Management Application running in 5 minutes!

## Prerequisites

- Python 3.9+
- AWS Account (for production) OR DynamoDB Local (for development)
- pip

## Local Development Setup

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Setup DynamoDB Local (Easiest for Quick Testing)

```bash
# Download DynamoDB Local
wget https://s3.us-west-2.amazonaws.com/dynamodb-local/dynamodb_local_latest.tar.gz
tar -xzf dynamodb_local_latest.tar.gz

# Install Java (if not already installed)
# Ubuntu/Debian: sudo apt install default-jre -y
# Mac: brew install openjdk

# Run DynamoDB Local
java -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -sharedDb &
```

### 3. Configure Environment

```bash
# Create .env file
cat > .env << EOF
DYNAMODB_ENDPOINT=http://localhost:8000
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=dummy
AWS_SECRET_ACCESS_KEY=dummy
JWT_SECRET_KEY=dev-secret-key-change-in-production
APP_ENV=development
EOF
```

### 4. Create Database Tables

```bash
python create_tables.py
```

### 5. Run the Application

```bash
python main.py
```

### 6. Test the API

Open your browser to:
- **API Docs**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/health

Or run the automated tests:
```bash
python test_api.py
```

## Quick API Test with cURL

```bash
# 1. Register a user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "full_name": "Admin User",
    "password": "password123",
    "role": "admin"
  }'

# 2. Login (save the token)
TOKEN=$(curl -X POST "http://localhost:8000/api/auth/login?email=admin@example.com&password=password123" \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")

# 3. Create an audit
curl -X POST http://localhost:8000/api/audits \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Q1 2024 Security Audit",
    "audit_type": "Security",
    "status": "in_progress",
    "priority": "high"
  }'

# 4. List all audits
curl -X GET http://localhost:8000/api/audits \
  -H "Authorization: Bearer $TOKEN"
```

## Using with AWS DynamoDB (Production)

### 1. Create IAM User

1. Go to AWS Console → IAM → Users
2. Create user with DynamoDB access
3. Save Access Key ID and Secret Access Key

### 2. Update .env

```bash
cat > .env << EOF
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-actual-access-key
AWS_SECRET_ACCESS_KEY=your-actual-secret-key
JWT_SECRET_KEY=generate-a-strong-random-key-here
APP_ENV=production
EOF
```

### 3. Create Tables

```bash
python create_tables.py
```

### 4. Run Application

```bash
python main.py
```

## Common Issues

### Port 8000 already in use
```bash
# Kill the process using port 8000
# Linux/Mac:
lsof -ti:8000 | xargs kill -9
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### DynamoDB Local won't start
```bash
# Make sure Java is installed
java -version

# Try running with verbose logging
java -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -sharedDb -inMemory
```

### Import errors
```bash
# Make sure virtual environment is activated
which python  # Should point to venv/bin/python

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

1. Explore the interactive API documentation at http://localhost:8000/api/docs
2. Create compliance workflows and tasks
3. Test the dashboard endpoints
4. Review the full README.md for detailed API documentation
5. Check DEPLOYMENT.md for production deployment guide

## Useful Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Run application
python main.py

# Run tests
python test_api.py

# Stop DynamoDB Local
pkill -f DynamoDBLocal

# View application logs (when running as service)
sudo journalctl -u audit-app -f

# Check DynamoDB tables (AWS CLI)
aws dynamodb list-tables --region us-east-1
```

## Need Help?

- Check the full README.md for detailed documentation
- Review DEPLOYMENT.md for AWS deployment
- Open the interactive docs at /api/docs for API reference
- Check the logs for error messages

Happy coding! 🚀
