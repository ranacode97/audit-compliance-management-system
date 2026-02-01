"""
Cloud-Based Audit & Compliance Management Application
Main FastAPI application with REST APIs for managing audit documentation and compliance workflows
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
from datetime import datetime
import uvicorn

from models import (
    AuditDocument, AuditDocumentCreate, AuditDocumentUpdate,
    ComplianceWorkflow, ComplianceWorkflowCreate, ComplianceWorkflowUpdate,
    ComplianceTask, ComplianceTaskCreate, ComplianceTaskUpdate,
    AuditFinding, AuditFindingCreate,
    User, UserCreate
)
from database import DynamoDBHandler
from auth import AuthHandler

# Initialize FastAPI app
app = FastAPI(
    title="Audit & Compliance Management API",
    description="Cloud-native backend for managing audit documentation and compliance workflows",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize handlers
db = DynamoDBHandler()
auth_handler = AuthHandler()
security = HTTPBearer()

# Dependency for authentication
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return current user"""
    token = credentials.credentials
    user_id = auth_handler.decode_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return user_id


# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "audit-compliance-api"
    }


# ==================== Authentication Endpoints ====================

@app.post("/api/auth/register", response_model=dict, tags=["Authentication"])
async def register(user: UserCreate):
    """Register a new user"""
    try:
        # Check if user already exists
        existing_user = db.get_user_by_email(user.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        hashed_password = auth_handler.hash_password(user.password)
        
        # Create user
        user_data = {
            "email": user.email,
            "full_name": user.full_name,
            "password": hashed_password,
            "role": user.role or "auditor"
        }
        
        created_user = db.create_user(user_data)
        
        # Generate token
        token = auth_handler.encode_token(created_user["user_id"])
        
        return {
            "user_id": created_user["user_id"],
            "email": created_user["email"],
            "token": token
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/auth/login", response_model=dict, tags=["Authentication"])
async def login(email: str, password: str):
    """Login user and return JWT token"""
    try:
        user = db.get_user_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Verify password
        if not auth_handler.verify_password(password, user["password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Generate token
        token = auth_handler.encode_token(user["user_id"])
        
        return {
            "user_id": user["user_id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "token": token
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Audit Document Endpoints ====================

@app.post("/api/audits", response_model=AuditDocument, tags=["Audit Documents"], status_code=status.HTTP_201_CREATED)
async def create_audit_document(
    audit: AuditDocumentCreate,
    user_id: str = Depends(get_current_user)
):
    """Create a new audit document"""
    try:
        audit_data = audit.dict()
        audit_data["created_by"] = user_id
        result = db.create_audit_document(audit_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/audits", response_model=List[AuditDocument], tags=["Audit Documents"])
async def list_audit_documents(
    status_filter: Optional[str] = None,
    user_id: str = Depends(get_current_user)
):
    """List all audit documents with optional status filter"""
    try:
        audits = db.list_audit_documents(status_filter=status_filter)
        return audits
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/audits/{audit_id}", response_model=AuditDocument, tags=["Audit Documents"])
async def get_audit_document(
    audit_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get a specific audit document by ID"""
    try:
        audit = db.get_audit_document(audit_id)
        if not audit:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Audit document not found"
            )
        return audit
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/audits/{audit_id}", response_model=AuditDocument, tags=["Audit Documents"])
async def update_audit_document(
    audit_id: str,
    audit_update: AuditDocumentUpdate,
    user_id: str = Depends(get_current_user)
):
    """Update an existing audit document"""
    try:
        # Check if audit exists
        existing_audit = db.get_audit_document(audit_id)
        if not existing_audit:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Audit document not found"
            )
        
        # Update audit
        update_data = audit_update.dict(exclude_unset=True)
        result = db.update_audit_document(audit_id, update_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/audits/{audit_id}", tags=["Audit Documents"], status_code=status.HTTP_204_NO_CONTENT)
async def delete_audit_document(
    audit_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete an audit document"""
    try:
        success = db.delete_audit_document(audit_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Audit document not found"
            )
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Audit Findings Endpoints ====================

@app.post("/api/audits/{audit_id}/findings", response_model=AuditFinding, tags=["Audit Findings"], status_code=status.HTTP_201_CREATED)
async def create_audit_finding(
    audit_id: str,
    finding: AuditFindingCreate,
    user_id: str = Depends(get_current_user)
):
    """Add a finding to an audit document"""
    try:
        # Verify audit exists
        audit = db.get_audit_document(audit_id)
        if not audit:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Audit document not found"
            )
        
        finding_data = finding.dict()
        finding_data["audit_id"] = audit_id
        finding_data["created_by"] = user_id
        
        result = db.create_audit_finding(finding_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/audits/{audit_id}/findings", response_model=List[AuditFinding], tags=["Audit Findings"])
async def list_audit_findings(
    audit_id: str,
    user_id: str = Depends(get_current_user)
):
    """List all findings for a specific audit"""
    try:
        findings = db.list_audit_findings(audit_id)
        return findings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Compliance Workflow Endpoints ====================

@app.post("/api/workflows", response_model=ComplianceWorkflow, tags=["Compliance Workflows"], status_code=status.HTTP_201_CREATED)
async def create_compliance_workflow(
    workflow: ComplianceWorkflowCreate,
    user_id: str = Depends(get_current_user)
):
    """Create a new compliance workflow"""
    try:
        workflow_data = workflow.dict()
        workflow_data["created_by"] = user_id
        result = db.create_compliance_workflow(workflow_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows", response_model=List[ComplianceWorkflow], tags=["Compliance Workflows"])
async def list_compliance_workflows(
    status_filter: Optional[str] = None,
    user_id: str = Depends(get_current_user)
):
    """List all compliance workflows"""
    try:
        workflows = db.list_compliance_workflows(status_filter=status_filter)
        return workflows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}", response_model=ComplianceWorkflow, tags=["Compliance Workflows"])
async def get_compliance_workflow(
    workflow_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get a specific compliance workflow"""
    try:
        workflow = db.get_compliance_workflow(workflow_id)
        if not workflow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow not found"
            )
        return workflow
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/workflows/{workflow_id}", response_model=ComplianceWorkflow, tags=["Compliance Workflows"])
async def update_compliance_workflow(
    workflow_id: str,
    workflow_update: ComplianceWorkflowUpdate,
    user_id: str = Depends(get_current_user)
):
    """Update a compliance workflow"""
    try:
        existing_workflow = db.get_compliance_workflow(workflow_id)
        if not existing_workflow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow not found"
            )
        
        update_data = workflow_update.dict(exclude_unset=True)
        result = db.update_compliance_workflow(workflow_id, update_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Compliance Task Endpoints ====================

@app.post("/api/workflows/{workflow_id}/tasks", response_model=ComplianceTask, tags=["Compliance Tasks"], status_code=status.HTTP_201_CREATED)
async def create_compliance_task(
    workflow_id: str,
    task: ComplianceTaskCreate,
    user_id: str = Depends(get_current_user)
):
    """Create a new task within a compliance workflow"""
    try:
        # Verify workflow exists
        workflow = db.get_compliance_workflow(workflow_id)
        if not workflow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow not found"
            )
        
        task_data = task.dict()
        task_data["workflow_id"] = workflow_id
        task_data["created_by"] = user_id
        
        result = db.create_compliance_task(task_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}/tasks", response_model=List[ComplianceTask], tags=["Compliance Tasks"])
async def list_compliance_tasks(
    workflow_id: str,
    user_id: str = Depends(get_current_user)
):
    """List all tasks for a specific workflow"""
    try:
        tasks = db.list_compliance_tasks(workflow_id)
        return tasks
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/tasks/{task_id}", response_model=ComplianceTask, tags=["Compliance Tasks"])
async def update_compliance_task(
    task_id: str,
    task_update: ComplianceTaskUpdate,
    user_id: str = Depends(get_current_user)
):
    """Update a compliance task"""
    try:
        update_data = task_update.dict(exclude_unset=True)
        result = db.update_compliance_task(task_id, update_data)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Dashboard & Analytics Endpoints ====================

@app.get("/api/dashboard/stats", tags=["Dashboard"])
async def get_dashboard_stats(user_id: str = Depends(get_current_user)):
    """Get dashboard statistics"""
    try:
        stats = {
            "total_audits": db.count_audit_documents(),
            "total_workflows": db.count_compliance_workflows(),
            "pending_tasks": db.count_pending_tasks(),
            "high_priority_findings": db.count_high_priority_findings()
        }
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/dashboard/recent-activity", tags=["Dashboard"])
async def get_recent_activity(
    limit: int = 10,
    user_id: str = Depends(get_current_user)
):
    """Get recent activity across all entities"""
    try:
        activity = db.get_recent_activity(limit=limit)
        return activity
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
