# AWS EC2 Deployment Guide

## Prerequisites

1. AWS Account with Free Tier eligible
2. AWS CLI installed and configured
3. SSH key pair for EC2 access
4. Basic understanding of AWS services

## Step 1: Launch EC2 Instance (Free Tier)

1. **Go to AWS EC2 Console**
   - Navigate to EC2 Dashboard
   - Click "Launch Instance"

2. **Configure Instance**
   - **Name**: `audit-compliance-app`
   - **AMI**: Ubuntu Server 22.04 LTS (Free tier eligible)
   - **Instance Type**: `t2.micro` (Free tier eligible)
   - **Key Pair**: Select or create a new key pair
   - **Network Settings**:
     - Auto-assign public IP: Enable
     - Security Group:
       - SSH (22) - Your IP
       - HTTP (80) - Anywhere
       - HTTPS (443) - Anywhere
       - Custom TCP (8000) - Anywhere (for API access)

3. **Storage**: 8 GB gp2 (Free tier eligible)

4. **Launch Instance**

## Step 2: Connect to EC2 Instance

```bash
# SSH into your instance
ssh -i /path/to/your-key.pem ubuntu@your-ec2-public-ip
```

## Step 3: Install Dependencies on EC2

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
sudo apt install python3-pip python3-venv -y

# Install Git
sudo apt install git -y

# Verify installations
python3 --version
pip3 --version
```

## Step 4: Clone or Upload Application

### Option A: Using Git (if you have a repository)
```bash
git clone <your-repo-url>
cd audit-compliance-app
```

### Option B: Using SCP (from your local machine)
```bash
scp -i /path/to/your-key.pem -r /path/to/audit-compliance-app ubuntu@your-ec2-public-ip:~/
```

## Step 5: Setup Application on EC2

```bash
# Navigate to application directory
cd ~/audit-compliance-app

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
cp .env.example .env
nano .env
```

### Configure .env file:
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=<your-access-key>
AWS_SECRET_ACCESS_KEY=<your-secret-key>
JWT_SECRET_KEY=<generate-a-strong-random-key>
APP_ENV=production
```

## Step 6: Setup DynamoDB Tables

### Option A: Using AWS DynamoDB (Recommended for Production)

1. **Create IAM User for DynamoDB Access**:
   ```bash
   # In AWS Console:
   # - Go to IAM → Users → Create User
   # - Attach policy: AmazonDynamoDBFullAccess
   # - Create access key and update .env file
   ```

2. **Create Tables**:
   ```bash
   python3 create_tables.py
   ```

### Option B: Using DynamoDB Local (for development/testing)

```bash
# Download DynamoDB Local
wget https://s3.us-west-2.amazonaws.com/dynamodb-local/dynamodb_local_latest.tar.gz
tar -xzf dynamodb_local_latest.tar.gz

# Install Java (required for DynamoDB Local)
sudo apt install default-jre -y

# Run DynamoDB Local in background
java -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -sharedDb &

# Update .env file
echo "DYNAMODB_ENDPOINT=http://localhost:8000" >> .env

# Create tables
python3 create_tables.py
```

## Step 7: Run Application

### Option A: Direct Run (for testing)
```bash
# Activate virtual environment
source venv/bin/activate

# Run the application
python3 main.py
```

### Option B: Using systemd (Production - Recommended)

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/audit-app.service
```

Add the following content:

```ini
[Unit]
Description=Audit Compliance API
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/audit-compliance-app
Environment="PATH=/home/ubuntu/audit-compliance-app/venv/bin"
ExecStart=/home/ubuntu/audit-compliance-app/venv/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service to start on boot
sudo systemctl enable audit-app

# Start the service
sudo systemctl start audit-app

# Check status
sudo systemctl status audit-app

# View logs
sudo journalctl -u audit-app -f
```

## Step 8: Setup Nginx Reverse Proxy (Optional but Recommended)

```bash
# Install Nginx
sudo apt install nginx -y

# Create Nginx configuration
sudo nano /etc/nginx/sites-available/audit-app
```

Add the following configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;  # or your EC2 public IP

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the configuration:

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/audit-app /etc/nginx/sites-enabled/

# Remove default site
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx

# Enable Nginx on boot
sudo systemctl enable nginx
```

## Step 9: Setup SSL with Let's Encrypt (Optional)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal is configured automatically
```

## Step 10: Access Your Application

Your API is now available at:
- **Direct**: `http://your-ec2-public-ip:8000`
- **Via Nginx**: `http://your-ec2-public-ip`
- **API Docs**: `http://your-ec2-public-ip/api/docs`

## Monitoring and Maintenance

### View Application Logs
```bash
# Systemd logs
sudo journalctl -u audit-app -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Restart Application
```bash
sudo systemctl restart audit-app
```

### Update Application
```bash
# Navigate to app directory
cd ~/audit-compliance-app

# Pull latest changes (if using Git)
git pull

# Activate virtual environment
source venv/bin/activate

# Install any new dependencies
pip install -r requirements.txt

# Restart the service
sudo systemctl restart audit-app
```

## Security Best Practices

1. **Restrict Security Group Rules**: Only allow necessary ports
2. **Use IAM Roles**: Attach IAM role to EC2 instead of using access keys
3. **Enable CloudWatch**: Monitor logs and metrics
4. **Regular Updates**: Keep system and packages updated
5. **Backup DynamoDB**: Enable point-in-time recovery
6. **Use Secrets Manager**: Store sensitive credentials in AWS Secrets Manager
7. **Enable HTTPS**: Use SSL certificates for production

## Cost Optimization (Free Tier)

- **EC2**: t2.micro - 750 hours/month free
- **DynamoDB**: 25 GB storage, 25 WCU, 25 RCU free
- **Data Transfer**: 15 GB out per month free
- **EBS**: 30 GB free

**Note**: Monitor your usage in AWS Billing Dashboard to avoid unexpected charges.

## Troubleshooting

### Application won't start
```bash
# Check logs
sudo journalctl -u audit-app -n 50

# Check if port is in use
sudo lsof -i :8000

# Verify environment variables
cat .env
```

### Can't connect to DynamoDB
```bash
# Test AWS credentials
aws dynamodb list-tables --region us-east-1

# Check IAM permissions
# Verify user has DynamoDB access
```

### Nginx issues
```bash
# Test configuration
sudo nginx -t

# Check error logs
sudo tail -f /var/log/nginx/error.log
```

## Additional Resources

- [AWS Free Tier](https://aws.amazon.com/free/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [DynamoDB Documentation](https://docs.aws.amazon.com/dynamodb/)
- [EC2 User Guide](https://docs.aws.amazon.com/ec2/)
