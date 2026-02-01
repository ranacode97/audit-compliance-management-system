"""
DynamoDB Database Handler
Manages all database operations for the audit and compliance system
"""

import boto3
from boto3.dynamodb.conditions import Key, Attr
from typing import Dict, List, Optional
from datetime import datetime
import uuid
import os


class DynamoDBHandler:
    """Handler for all DynamoDB operations"""
    
    def __init__(self):
        """Initialize DynamoDB client and tables"""
        # Use local endpoint for development, AWS for production
        endpoint_url = os.getenv('DYNAMODB_ENDPOINT', None)
        
        if endpoint_url:
            self.dynamodb = boto3.resource(
                'dynamodb',
                endpoint_url=endpoint_url,
                region_name='us-east-1',
                aws_access_key_id='dummy',
                aws_secret_access_key='dummy'
            )
        else:
            self.dynamodb = boto3.resource('dynamodb', region_name=os.getenv('AWS_REGION', 'us-east-1'))
        
        # Table names
        self.users_table_name = 'audit-users'
        self.audits_table_name = 'audit-documents'
        self.findings_table_name = 'audit-findings'
        self.workflows_table_name = 'compliance-workflows'
        self.tasks_table_name = 'compliance-tasks'
        
        # Get table references
        self.users_table = self.dynamodb.Table(self.users_table_name)
        self.audits_table = self.dynamodb.Table(self.audits_table_name)
        self.findings_table = self.dynamodb.Table(self.findings_table_name)
        self.workflows_table = self.dynamodb.Table(self.workflows_table_name)
        self.tasks_table = self.dynamodb.Table(self.tasks_table_name)
    
    # ==================== User Operations ====================
    
    def create_user(self, user_data: Dict) -> Dict:
        """Create a new user"""
        user_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        item = {
            'user_id': user_id,
            'email': user_data['email'],
            'full_name': user_data['full_name'],
            'password': user_data['password'],
            'role': user_data.get('role', 'auditor'),
            'created_at': timestamp,
        }
        
        self.users_table.put_item(Item=item)
        return item
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        response = self.users_table.scan(
            FilterExpression=Attr('email').eq(email)
        )
        items = response.get('Items', [])
        return items[0] if items else None
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        response = self.users_table.get_item(Key={'user_id': user_id})
        return response.get('Item')
    
    # ==================== Audit Document Operations ====================
    
    def create_audit_document(self, audit_data: Dict) -> Dict:
        """Create a new audit document"""
        audit_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        item = {
            'audit_id': audit_id,
            'title': audit_data['title'],
            'description': audit_data.get('description', ''),
            'audit_type': audit_data['audit_type'],
            'scope': audit_data.get('scope', ''),
            'department': audit_data.get('department', ''),
            'assigned_to': audit_data.get('assigned_to', ''),
            'start_date': audit_data.get('start_date', ''),
            'end_date': audit_data.get('end_date', ''),
            'status': audit_data.get('status', 'draft'),
            'priority': audit_data.get('priority', 'medium'),
            'created_by': audit_data['created_by'],
            'created_at': timestamp,
            'updated_at': timestamp,
        }
        
        self.audits_table.put_item(Item=item)
        return item
    
    def get_audit_document(self, audit_id: str) -> Optional[Dict]:
        """Get audit document by ID"""
        response = self.audits_table.get_item(Key={'audit_id': audit_id})
        return response.get('Item')
    
    def list_audit_documents(self, status_filter: Optional[str] = None) -> List[Dict]:
        """List all audit documents with optional status filter"""
        if status_filter:
            response = self.audits_table.scan(
                FilterExpression=Attr('status').eq(status_filter)
            )
        else:
            response = self.audits_table.scan()
        
        return response.get('Items', [])
    
    def update_audit_document(self, audit_id: str, update_data: Dict) -> Dict:
        """Update an audit document"""
        timestamp = datetime.utcnow().isoformat()
        
        # Build update expression
        update_expr = "SET updated_at = :updated_at"
        expr_attr_values = {':updated_at': timestamp}
        
        for key, value in update_data.items():
            if value is not None:
                update_expr += f", {key} = :{key}"
                expr_attr_values[f':{key}'] = value
        
        response = self.audits_table.update_item(
            Key={'audit_id': audit_id},
            UpdateExpression=update_expr,
            ExpressionAttributeValues=expr_attr_values,
            ReturnValues='ALL_NEW'
        )
        
        return response.get('Attributes', {})
    
    def delete_audit_document(self, audit_id: str) -> bool:
        """Delete an audit document"""
        try:
            self.audits_table.delete_item(Key={'audit_id': audit_id})
            return True
        except Exception:
            return False
    
    def count_audit_documents(self) -> int:
        """Count total audit documents"""
        response = self.audits_table.scan(Select='COUNT')
        return response.get('Count', 0)
    
    # ==================== Audit Finding Operations ====================
    
    def create_audit_finding(self, finding_data: Dict) -> Dict:
        """Create a new audit finding"""
        finding_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        item = {
            'finding_id': finding_id,
            'audit_id': finding_data['audit_id'],
            'title': finding_data['title'],
            'description': finding_data['description'],
            'severity': finding_data['severity'],
            'category': finding_data['category'],
            'recommendation': finding_data.get('recommendation', ''),
            'responsible_party': finding_data.get('responsible_party', ''),
            'target_resolution_date': finding_data.get('target_resolution_date', ''),
            'status': finding_data.get('status', 'open'),
            'created_by': finding_data['created_by'],
            'created_at': timestamp,
            'updated_at': timestamp,
        }
        
        self.findings_table.put_item(Item=item)
        return item
    
    def list_audit_findings(self, audit_id: str) -> List[Dict]:
        """List all findings for a specific audit"""
        response = self.findings_table.scan(
            FilterExpression=Attr('audit_id').eq(audit_id)
        )
        return response.get('Items', [])
    
    def count_high_priority_findings(self) -> int:
        """Count findings with high or critical severity"""
        response = self.findings_table.scan(
            FilterExpression=Attr('severity').is_in(['high', 'critical']) & Attr('status').ne('resolved'),
            Select='COUNT'
        )
        return response.get('Count', 0)
    
    # ==================== Compliance Workflow Operations ====================
    
    def create_compliance_workflow(self, workflow_data: Dict) -> Dict:
        """Create a new compliance workflow"""
        workflow_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        item = {
            'workflow_id': workflow_id,
            'name': workflow_data['name'],
            'description': workflow_data.get('description', ''),
            'regulation': workflow_data['regulation'],
            'frequency': workflow_data['frequency'],
            'next_review_date': workflow_data.get('next_review_date', ''),
            'status': workflow_data.get('status', 'active'),
            'priority': workflow_data.get('priority', 'medium'),
            'owner': workflow_data.get('owner', ''),
            'created_by': workflow_data['created_by'],
            'created_at': timestamp,
            'updated_at': timestamp,
        }
        
        self.workflows_table.put_item(Item=item)
        return item
    
    def get_compliance_workflow(self, workflow_id: str) -> Optional[Dict]:
        """Get compliance workflow by ID"""
        response = self.workflows_table.get_item(Key={'workflow_id': workflow_id})
        return response.get('Item')
    
    def list_compliance_workflows(self, status_filter: Optional[str] = None) -> List[Dict]:
        """List all compliance workflows"""
        if status_filter:
            response = self.workflows_table.scan(
                FilterExpression=Attr('status').eq(status_filter)
            )
        else:
            response = self.workflows_table.scan()
        
        return response.get('Items', [])
    
    def update_compliance_workflow(self, workflow_id: str, update_data: Dict) -> Dict:
        """Update a compliance workflow"""
        timestamp = datetime.utcnow().isoformat()
        
        update_expr = "SET updated_at = :updated_at"
        expr_attr_values = {':updated_at': timestamp}
        
        for key, value in update_data.items():
            if value is not None:
                update_expr += f", {key} = :{key}"
                expr_attr_values[f':{key}'] = value
        
        response = self.workflows_table.update_item(
            Key={'workflow_id': workflow_id},
            UpdateExpression=update_expr,
            ExpressionAttributeValues=expr_attr_values,
            ReturnValues='ALL_NEW'
        )
        
        return response.get('Attributes', {})
    
    def count_compliance_workflows(self) -> int:
        """Count total compliance workflows"""
        response = self.workflows_table.scan(Select='COUNT')
        return response.get('Count', 0)
    
    # ==================== Compliance Task Operations ====================
    
    def create_compliance_task(self, task_data: Dict) -> Dict:
        """Create a new compliance task"""
        task_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        item = {
            'task_id': task_id,
            'workflow_id': task_data['workflow_id'],
            'title': task_data['title'],
            'description': task_data.get('description', ''),
            'assigned_to': task_data.get('assigned_to', ''),
            'due_date': task_data.get('due_date', ''),
            'status': task_data.get('status', 'todo'),
            'priority': task_data.get('priority', 'medium'),
            'evidence_required': task_data.get('evidence_required', False),
            'evidence_links': task_data.get('evidence_links', []),
            'created_by': task_data['created_by'],
            'created_at': timestamp,
            'updated_at': timestamp,
            'completed_at': None,
        }
        
        self.tasks_table.put_item(Item=item)
        return item
    
    def list_compliance_tasks(self, workflow_id: str) -> List[Dict]:
        """List all tasks for a specific workflow"""
        response = self.tasks_table.scan(
            FilterExpression=Attr('workflow_id').eq(workflow_id)
        )
        return response.get('Items', [])
    
    def update_compliance_task(self, task_id: str, update_data: Dict) -> Optional[Dict]:
        """Update a compliance task"""
        timestamp = datetime.utcnow().isoformat()
        
        update_expr = "SET updated_at = :updated_at"
        expr_attr_values = {':updated_at': timestamp}
        
        for key, value in update_data.items():
            if value is not None:
                update_expr += f", {key} = :{key}"
                expr_attr_values[f':{key}'] = value
        
        try:
            response = self.tasks_table.update_item(
                Key={'task_id': task_id},
                UpdateExpression=update_expr,
                ExpressionAttributeValues=expr_attr_values,
                ReturnValues='ALL_NEW'
            )
            return response.get('Attributes', {})
        except Exception:
            return None
    
    def count_pending_tasks(self) -> int:
        """Count tasks that are not completed"""
        response = self.tasks_table.scan(
            FilterExpression=Attr('status').is_in(['todo', 'in_progress', 'blocked']),
            Select='COUNT'
        )
        return response.get('Count', 0)
    
    # ==================== Dashboard Operations ====================
    
    def get_recent_activity(self, limit: int = 10) -> List[Dict]:
        """Get recent activity across all entities"""
        activities = []
        
        # Get recent audits
        audits = self.list_audit_documents()
        for audit in audits[:limit]:
            activities.append({
                'type': 'audit',
                'id': audit['audit_id'],
                'title': audit['title'],
                'timestamp': audit['updated_at'],
                'status': audit['status']
            })
        
        # Get recent workflows
        workflows = self.list_compliance_workflows()
        for workflow in workflows[:limit]:
            activities.append({
                'type': 'workflow',
                'id': workflow['workflow_id'],
                'title': workflow['name'],
                'timestamp': workflow['updated_at'],
                'status': workflow['status']
            })
        
        # Sort by timestamp and return top N
        activities.sort(key=lambda x: x['timestamp'], reverse=True)
        return activities[:limit]
