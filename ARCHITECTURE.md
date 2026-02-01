# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          Client Layer                            │
│  (Web Browser, Mobile App, API Clients, Postman, etc.)         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTPS
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                     Nginx Reverse Proxy                          │
│              (Optional - Production Recommended)                 │
│  - SSL/TLS Termination                                          │
│  - Load Balancing                                               │
│  - Static File Serving                                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP (Internal)
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                     FastAPI Application                          │
│                  (EC2 t2.micro - Free Tier)                     │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  API Routes Layer                        │  │
│  │  - Authentication Endpoints (/api/auth/*)               │  │
│  │  - Audit Document Endpoints (/api/audits/*)            │  │
│  │  - Compliance Workflow Endpoints (/api/workflows/*)    │  │
│  │  - Dashboard & Analytics (/api/dashboard/*)            │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼─────────────────────────────────────┐  │
│  │              Business Logic Layer                        │  │
│  │  - Request Validation (Pydantic Models)                 │  │
│  │  - Authentication (JWT + bcrypt)                        │  │
│  │  - Authorization (Role-based)                           │  │
│  │  - Data Processing                                      │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼─────────────────────────────────────┐  │
│  │             Database Handler Layer                       │  │
│  │  - DynamoDB Operations                                  │  │
│  │  - CRUD Methods                                         │  │
│  │  - Query Optimization                                   │  │
│  └────────────────────┬─────────────────────────────────────┘  │
└───────────────────────┼──────────────────────────────────────────┘
                        │
                        │ AWS SDK (boto3)
                        │
┌───────────────────────▼──────────────────────────────────────────┐
│                    AWS DynamoDB (NoSQL)                          │
│                     (Free Tier Eligible)                         │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ audit-users  │  │audit-documents│ │audit-findings│         │
│  │              │  │              │  │              │         │
│  │ PK: user_id  │  │PK: audit_id  │  │PK:finding_id │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐                           │
│  │compliance-   │  │compliance-   │                           │
│  │workflows     │  │tasks         │                           │
│  │              │  │              │                           │
│  │PK:workflow_id│  │PK: task_id   │                           │
│  └──────────────┘  └──────────────┘                           │
└──────────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### 1. Application Layer (FastAPI)

**Technology**: Python 3.9+ with FastAPI framework

**Responsibilities**:
- HTTP request handling
- Route management
- Authentication & authorization
- Input validation
- Response formatting
- Error handling

**Key Files**:
- `main.py` - Main application and route definitions
- `models.py` - Pydantic models for validation
- `auth.py` - JWT authentication logic
- `database.py` - Database operations

### 2. Data Layer (DynamoDB)

**Tables**:

#### audit-users
- **Purpose**: Store user accounts and credentials
- **Primary Key**: user_id (String)
- **Attributes**: email, full_name, password (hashed), role, created_at

#### audit-documents
- **Purpose**: Store audit documentation
- **Primary Key**: audit_id (String)
- **Attributes**: title, description, audit_type, status, priority, department, dates, created_by, timestamps

#### audit-findings
- **Purpose**: Store audit findings and issues
- **Primary Key**: finding_id (String)
- **Attributes**: audit_id, title, description, severity, category, recommendation, status, timestamps

#### compliance-workflows
- **Purpose**: Store compliance workflow definitions
- **Primary Key**: workflow_id (String)
- **Attributes**: name, regulation, frequency, status, priority, owner, timestamps

#### compliance-tasks
- **Purpose**: Store compliance tasks and evidence
- **Primary Key**: task_id (String)
- **Attributes**: workflow_id, title, description, assigned_to, due_date, status, evidence, timestamps

### 3. Security Layer

**Authentication**:
- JWT (JSON Web Tokens) for stateless authentication
- Token expiry: 24 hours
- HS256 algorithm for signing

**Password Security**:
- bcrypt hashing with automatic salt generation
- Minimum password length: 8 characters
- Secure password verification

**API Security**:
- Bearer token authentication on protected endpoints
- CORS configuration for cross-origin requests
- Input validation via Pydantic models
- Role-based access control

## Data Flow

### Example: Creating an Audit Document

```
1. Client Request
   POST /api/audits
   Headers: Authorization: Bearer <JWT_TOKEN>
   Body: {audit_data}
   │
   ▼
2. Nginx (Optional)
   - SSL/TLS termination
   - Forward to FastAPI
   │
   ▼
3. FastAPI - Route Handler
   - Extract JWT from headers
   │
   ▼
4. Authentication Middleware
   - Decode JWT token
   - Verify user_id
   - Return user_id if valid
   │
   ▼
5. Request Validation
   - Validate request body against AuditDocumentCreate model
   - Check required fields
   - Validate data types
   │
   ▼
6. Business Logic
   - Add created_by from authenticated user
   - Set timestamps
   - Prepare data for database
   │
   ▼
7. Database Handler
   - Generate unique audit_id (UUID)
   - Create DynamoDB item
   - Execute PutItem operation
   │
   ▼
8. DynamoDB
   - Store item in audit-documents table
   - Return success
   │
   ▼
9. Response
   - Format response with AuditDocument model
   - Return HTTP 201 Created
   - Include audit details in response body
```

## Deployment Architecture

### Development Environment
```
Developer Machine
├── Python Virtual Environment
├── DynamoDB Local (port 8000)
└── FastAPI Application (port 8000 or 8001)
```

### Production Environment (AWS)
```
┌─────────────────────────────────────────────────────┐
│                    AWS Cloud                        │
│                                                     │
│  ┌──────────────────────────────────────────────┐  │
│  │         VPC (Virtual Private Cloud)          │  │
│  │                                              │  │
│  │  ┌────────────────────────────────────────┐ │  │
│  │  │  Public Subnet                         │ │  │
│  │  │                                        │ │  │
│  │  │  ┌──────────────────────────────────┐ │ │  │
│  │  │  │    EC2 Instance (t2.micro)       │ │ │  │
│  │  │  │    - Ubuntu 22.04                │ │ │  │
│  │  │  │    - FastAPI Application        │ │ │  │
│  │  │  │    - Nginx (Optional)           │ │ │  │
│  │  │  │    - systemd Service            │ │ │  │
│  │  │  └──────────────────────────────────┘ │ │  │
│  │  │                                        │ │  │
│  │  │  Security Group:                       │ │  │
│  │  │  - Port 22 (SSH) - Your IP            │ │  │
│  │  │  - Port 80 (HTTP) - 0.0.0.0/0         │ │  │
│  │  │  - Port 443 (HTTPS) - 0.0.0.0/0       │ │  │
│  │  │  - Port 8000 (API) - 0.0.0.0/0        │ │  │
│  │  └────────────────────────────────────────┘ │  │
│  │                                              │  │
│  └──────────────────────────────────────────────┘  │
│                       │                             │
│                       │ AWS SDK                     │
│                       │                             │
│  ┌────────────────────▼──────────────────────────┐ │
│  │         DynamoDB (Managed Service)           │ │
│  │         - Pay-per-request billing            │ │
│  │         - Auto-scaling                       │ │
│  │         - Multi-AZ replication               │ │
│  └──────────────────────────────────────────────┘ │
│                                                     │
│  ┌──────────────────────────────────────────────┐ │
│  │         CloudWatch (Monitoring)              │ │
│  │         - Application logs                   │ │
│  │         - Metrics & alarms                   │ │
│  └──────────────────────────────────────────────┘ │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## Scalability Considerations

### Current Architecture (Free Tier)
- Single EC2 t2.micro instance
- Suitable for: Development, testing, small teams (< 10 users)
- Expected load: < 100 requests/minute

### Future Scaling Options

1. **Application Tier**:
   - Multiple EC2 instances behind Application Load Balancer
   - Auto Scaling Group for dynamic scaling
   - Container-based deployment (ECS/EKS)

2. **Database Tier**:
   - DynamoDB auto-scales read/write capacity
   - Add Global Secondary Indexes for complex queries
   - Enable DynamoDB Streams for event-driven workflows

3. **Caching Layer**:
   - ElastiCache (Redis/Memcached) for frequently accessed data
   - CloudFront CDN for static content

4. **Monitoring & Logging**:
   - CloudWatch for metrics and logs
   - X-Ray for distributed tracing
   - SNS for alerts and notifications

## Security Architecture

### Layers of Security

1. **Network Security**:
   - VPC with public/private subnets
   - Security Groups (instance-level firewall)
   - Network ACLs (subnet-level firewall)
   - HTTPS/TLS for all external communication

2. **Application Security**:
   - JWT authentication
   - Password hashing (bcrypt)
   - Input validation
   - CORS configuration
   - Rate limiting (future)

3. **Data Security**:
   - DynamoDB encryption at rest
   - Encryption in transit (TLS)
   - IAM roles for service authentication
   - No hardcoded credentials

4. **Access Control**:
   - Role-based access control (RBAC)
   - Least privilege principle
   - Separate IAM policies for different services

## Monitoring & Observability

### What to Monitor

1. **Application Metrics**:
   - Request rate
   - Response times
   - Error rates
   - Active users

2. **Infrastructure Metrics**:
   - CPU utilization
   - Memory usage
   - Disk I/O
   - Network throughput

3. **Database Metrics**:
   - Read/Write capacity units
   - Throttled requests
   - Table size
   - Query latency

### Logging Strategy

1. **Application Logs**:
   - Request/response logs
   - Authentication events
   - Error traces
   - Audit trail

2. **Infrastructure Logs**:
   - System logs
   - Nginx access/error logs
   - Security events

3. **Centralized Logging**:
   - CloudWatch Logs
   - Log aggregation
   - Log retention policies

## Disaster Recovery

### Backup Strategy

1. **DynamoDB**:
   - Point-in-time recovery (PITR)
   - On-demand backups
   - Cross-region replication (if needed)

2. **Application**:
   - Version control (Git)
   - AMI snapshots of EC2 instances
   - Infrastructure as Code

### Recovery Objectives

- **RTO (Recovery Time Objective)**: < 1 hour
- **RPO (Recovery Point Objective)**: < 5 minutes

## Cost Optimization

### Current Costs (Free Tier)

- EC2 t2.micro: FREE (750 hours/month)
- DynamoDB: FREE (25 GB, 25 WCU, 25 RCU)
- Data Transfer: FREE (15 GB out/month)
- **Total Estimated Cost**: $0/month (within free tier limits)

### Cost Monitoring

- Enable AWS Cost Explorer
- Set up billing alerts
- Tag resources for cost allocation
- Review usage monthly

## Technology Stack Summary

| Component | Technology | Version |
|-----------|-----------|---------|
| Runtime | Python | 3.9+ |
| Framework | FastAPI | 0.109.0 |
| Server | Uvicorn | 0.27.0 |
| Database | AWS DynamoDB | Managed |
| Authentication | JWT + bcrypt | - |
| Reverse Proxy | Nginx | 1.18+ |
| Operating System | Ubuntu | 22.04 LTS |
| Cloud Provider | AWS | - |
| Version Control | Git | - |
