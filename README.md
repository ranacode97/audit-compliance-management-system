# Cloud-Based Audit & Compliance Management Application

A cloud-native backend application built with FastAPI and AWS services to manage audit documentation and compliance workflows. Designed to run on AWS Free Tier with a focus on security, reliability, and scalability.

## 🚀 Features

### Audit Management
- Create, read, update, and delete audit documents
- Track audit status (draft, in progress, under review, completed, archived)
- Assign audits to team members
- Set priorities and deadlines
- Comprehensive audit documentation

### Audit Findings
- Document audit findings with severity levels
- Categorize findings (control weakness, non-compliance, process gaps, etc.)
- Track remediation progress
- Assign responsible parties
- Set target resolution dates

### Compliance Workflows
- Create compliance workflows for various regulations (SOX, GDPR, HIPAA, ISO 27001, PCI DSS)
- Define workflow frequency (daily, weekly, monthly, quarterly, annually)
- Track workflow status and priorities
- Assign workflow owners
- Schedule automated reviews

### Compliance Tasks
- Create and manage tasks within workflows
- Assign tasks to team members
- Set due dates and priorities
- Track task completion
- Attach evidence and documentation links

### Security & Authentication
- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control (Admin, Auditor, Compliance Officer, Viewer)
- Secure API endpoints

### Dashboard & Analytics
- Real-time statistics
- Recent activity tracking
- Pending tasks overview
- High-priority findings alerts

## 🏗️ Architecture

```
┌─────────────────┐
│   FastAPI App   │
│   (EC2 t2.micro)│
└────────┬────────┘
         │
         ├──────────┐
         │          │
    ┌────▼────┐ ┌──▼──────────┐
    │DynamoDB │ │ CloudWatch  │
    │(5 Tables)│ │  (Logging)  │
    └─────────┘ └─────────────┘
```

### Technology Stack
- **Backend Framework**: FastAPI (Python)
- **Database**: AWS DynamoDB
- **Authentication**: JWT + bcrypt
- **Hosting**: AWS EC2 (Free Tier)
- **API Documentation**: Swagger/OpenAPI (auto-generated)

## 📋 Prerequisites

- Python 3.9 or higher
- AWS Account (Free Tier eligible)
- pip (Python package manager)
- Git

## 🛠️ Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd audit-compliance-app
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your configuration
nano .env
```

Required environment variables:
```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
```

### 5. Setup DynamoDB Tables

#### Option A: AWS DynamoDB (Production)
```bash
python create_tables.py
```

#### Option B: DynamoDB Local (Development)
```bash
# Download and run DynamoDB Local
wget https://s3.us-west-2.amazonaws.com/dynamodb-local/dynamodb_local_latest.tar.gz
tar -xzf dynamodb_local_latest.tar.gz
java -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -sharedDb &

# Update .env
echo "DYNAMODB_ENDPOINT=http://localhost:8000" >> .env

# Create tables
python create_tables.py
```

### 6. Run the Application

```bash
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "full_name": "John Doe",
  "password": "securepassword123",
  "role": "auditor"
}
```

#### Login
```http
POST /api/auth/login?email=user@example.com&password=securepassword123
```

### Audit Document Endpoints

#### Create Audit
```http
POST /api/audits
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Q4 2024 Financial Audit",
  "description": "Quarterly financial audit",
  "audit_type": "Financial",
  "status": "draft",
  "priority": "high",
  "department": "Finance"
}
```

#### List Audits
```http
GET /api/audits
Authorization: Bearer <token>
```

#### Get Specific Audit
```http
GET /api/audits/{audit_id}
Authorization: Bearer <token>
```

#### Update Audit
```http
PUT /api/audits/{audit_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "in_progress"
}
```

#### Delete Audit
```http
DELETE /api/audits/{audit_id}
Authorization: Bearer <token>
```

### Audit Finding Endpoints

#### Create Finding
```http
POST /api/audits/{audit_id}/findings
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Inadequate Access Controls",
  "description": "User permissions not properly segregated",
  "severity": "high",
  "category": "Control Weakness",
  "recommendation": "Implement role-based access control"
}
```

#### List Findings
```http
GET /api/audits/{audit_id}/findings
Authorization: Bearer <token>
```

### Compliance Workflow Endpoints

#### Create Workflow
```http
POST /api/workflows
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "SOX Compliance Review",
  "description": "Quarterly SOX compliance check",
  "regulation": "SOX",
  "frequency": "quarterly",
  "priority": "high"
}
```

#### List Workflows
```http
GET /api/workflows
Authorization: Bearer <token>
```

### Compliance Task Endpoints

#### Create Task
```http
POST /api/workflows/{workflow_id}/tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Review access logs",
  "description": "Review all system access logs for anomalies",
  "priority": "high",
  "evidence_required": true
}
```

#### List Tasks
```http
GET /api/workflows/{workflow_id}/tasks
Authorization: Bearer <token>
```

### Dashboard Endpoints

#### Get Statistics
```http
GET /api/dashboard/stats
Authorization: Bearer <token>
```

#### Get Recent Activity
```http
GET /api/dashboard/recent-activity?limit=10
Authorization: Bearer <token>
```

## 🗄️ Database Schema

### DynamoDB Tables

1. **audit-users**
   - Primary Key: `user_id`
   - Attributes: email, full_name, password (hashed), role, created_at

2. **audit-documents**
   - Primary Key: `audit_id`
   - Attributes: title, description, audit_type, status, priority, created_by, etc.

3. **audit-findings**
   - Primary Key: `finding_id`
   - Attributes: audit_id, title, severity, category, status, etc.

4. **compliance-workflows**
   - Primary Key: `workflow_id`
   - Attributes: name, regulation, frequency, status, priority, etc.

5. **compliance-tasks**
   - Primary Key: `task_id`
   - Attributes: workflow_id, title, status, assigned_to, due_date, etc.

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt for password security
- **CORS Configuration**: Configurable cross-origin requests
- **Input Validation**: Pydantic models for request validation
- **Role-Based Access**: Different permission levels for users
- **Environment Variables**: Sensitive data stored in .env files

## 📊 AWS Free Tier Usage

This application is designed to stay within AWS Free Tier limits:

- **EC2**: t2.micro instance (750 hours/month free)
- **DynamoDB**: 
  - 25 GB of storage
  - 25 WCU (Write Capacity Units)
  - 25 RCU (Read Capacity Units)
  - On-demand pricing (pay per request) recommended
- **Data Transfer**: 15 GB outbound per month free

## 🚀 Deployment

For detailed deployment instructions to AWS EC2, see [DEPLOYMENT.md](DEPLOYMENT.md).

Quick deployment steps:
1. Launch EC2 t2.micro instance
2. Install Python and dependencies
3. Configure AWS credentials
4. Create DynamoDB tables
5. Run the application with systemd
6. (Optional) Setup Nginx reverse proxy
7. (Optional) Configure SSL with Let's Encrypt

## 🧪 Testing

### Manual Testing with cURL

```bash
# Register a user
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "testpassword123"
  }'

# Login
curl -X POST "http://localhost:8000/api/auth/login?email=test@example.com&password=testpassword123"

# Create an audit (use token from login)
curl -X POST http://localhost:8000/api/audits \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Audit",
    "audit_type": "Internal",
    "status": "draft"
  }'
```

### Interactive API Testing

Visit http://localhost:8000/api/docs for interactive API documentation powered by Swagger UI.

## 📝 Project Structure

```
audit-compliance-app/
├── main.py                 # FastAPI application and routes
├── models.py              # Pydantic models for validation
├── database.py            # DynamoDB operations handler
├── auth.py                # Authentication and JWT handling
├── create_tables.py       # DynamoDB table creation script
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variable template
├── DEPLOYMENT.md         # Deployment guide
└── README.md             # This file
```

## 🤝 Contributing

This is a portfolio project. Suggestions and feedback are welcome!

## 📄 License

This project is open source and available for educational purposes.

## 📧 Contact

For questions or feedback about this project, please reach out via your preferred contact method.

## 🎯 Future Enhancements

- [ ] Email notifications for due tasks
- [ ] File upload for evidence documents (S3 integration)
- [ ] Advanced reporting and analytics
- [ ] Integration with external audit tools
- [ ] Mobile-responsive frontend
- [ ] Automated compliance checks
- [ ] Role-based dashboard customization
- [ ] Export to PDF functionality
- [ ] Multi-tenant support
- [ ] Audit trail and change history

## ✅ Project Status

**Status**: In Progress - Backend Complete, Ready for Deployment

**Completed**:
- ✅ RESTful API design and implementation
- ✅ DynamoDB integration
- ✅ JWT authentication
- ✅ All CRUD operations
- ✅ Comprehensive API documentation
- ✅ AWS deployment guide
- ✅ Local development setup

**Next Steps**:
- Deploy to AWS EC2
- Add comprehensive error handling
- Implement logging with CloudWatch
- Build frontend interface
- Add automated tests
