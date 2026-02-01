"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ==================== Enums ====================

class AuditStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    UNDER_REVIEW = "under_review"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class WorkflowStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class UserRole(str, Enum):
    ADMIN = "admin"
    AUDITOR = "auditor"
    COMPLIANCE_OFFICER = "compliance_officer"
    VIEWER = "viewer"


# ==================== User Models ====================

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: Optional[UserRole] = UserRole.AUDITOR


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class User(UserBase):
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Audit Document Models ====================

class AuditDocumentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    audit_type: str = Field(..., examples=["Internal", "External", "Compliance", "Financial"])
    scope: Optional[str] = None
    department: Optional[str] = None
    assigned_to: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: AuditStatus = AuditStatus.DRAFT
    priority: Priority = Priority.MEDIUM


class AuditDocumentCreate(AuditDocumentBase):
    pass


class AuditDocumentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    audit_type: Optional[str] = None
    scope: Optional[str] = None
    department: Optional[str] = None
    assigned_to: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[AuditStatus] = None
    priority: Optional[Priority] = None


class AuditDocument(AuditDocumentBase):
    audit_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Audit Finding Models ====================

class AuditFindingBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str
    severity: Severity
    category: str = Field(..., examples=["Control Weakness", "Non-Compliance", "Process Gap", "Data Issue"])
    recommendation: Optional[str] = None
    responsible_party: Optional[str] = None
    target_resolution_date: Optional[datetime] = None
    status: str = Field(default="open", examples=["open", "in_progress", "resolved", "accepted_risk"])


class AuditFindingCreate(AuditFindingBase):
    pass


class AuditFinding(AuditFindingBase):
    finding_id: str
    audit_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Compliance Workflow Models ====================

class ComplianceWorkflowBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    regulation: str = Field(..., examples=["SOX", "GDPR", "HIPAA", "ISO 27001", "PCI DSS"])
    frequency: str = Field(..., examples=["daily", "weekly", "monthly", "quarterly", "annually"])
    next_review_date: Optional[datetime] = None
    status: WorkflowStatus = WorkflowStatus.ACTIVE
    priority: Priority = Priority.MEDIUM
    owner: Optional[str] = None


class ComplianceWorkflowCreate(ComplianceWorkflowBase):
    pass


class ComplianceWorkflowUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    regulation: Optional[str] = None
    frequency: Optional[str] = None
    next_review_date: Optional[datetime] = None
    status: Optional[WorkflowStatus] = None
    priority: Optional[Priority] = None
    owner: Optional[str] = None


class ComplianceWorkflow(ComplianceWorkflowBase):
    workflow_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Compliance Task Models ====================

class ComplianceTaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    status: TaskStatus = TaskStatus.TODO
    priority: Priority = Priority.MEDIUM
    evidence_required: bool = False
    evidence_links: Optional[List[str]] = []


class ComplianceTaskCreate(ComplianceTaskBase):
    pass


class ComplianceTaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[TaskStatus] = None
    priority: Optional[Priority] = None
    evidence_required: Optional[bool] = None
    evidence_links: Optional[List[str]] = None
    completed_at: Optional[datetime] = None


class ComplianceTask(ComplianceTaskBase):
    task_id: str
    workflow_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
