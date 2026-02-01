"""
DynamoDB Table Setup Script
Creates all required tables for the audit and compliance system
"""

import boto3
import os
from botocore.exceptions import ClientError


def create_tables():
    """Create all DynamoDB tables"""
    
    # Configure DynamoDB client
    endpoint_url = os.getenv('DYNAMODB_ENDPOINT', None)
    
    if endpoint_url:
        # Local DynamoDB for development
        dynamodb = boto3.client(
            'dynamodb',
            endpoint_url=endpoint_url,
            region_name='us-east-1',
            aws_access_key_id='dummy',
            aws_secret_access_key='dummy'
        )
    else:
        # AWS DynamoDB for production
        dynamodb = boto3.client('dynamodb', region_name=os.getenv('AWS_REGION', 'us-east-1'))
    
    # Table definitions
    tables = [
        {
            'TableName': 'audit-users',
            'KeySchema': [
                {'AttributeName': 'user_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'user_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'audit-documents',
            'KeySchema': [
                {'AttributeName': 'audit_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'audit_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'audit-findings',
            'KeySchema': [
                {'AttributeName': 'finding_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'finding_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'compliance-workflows',
            'KeySchema': [
                {'AttributeName': 'workflow_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'workflow_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        },
        {
            'TableName': 'compliance-tasks',
            'KeySchema': [
                {'AttributeName': 'task_id', 'KeyType': 'HASH'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'task_id', 'AttributeType': 'S'}
            ],
            'BillingMode': 'PAY_PER_REQUEST'
        }
    ]
    
    # Create tables
    for table_def in tables:
        try:
            print(f"Creating table: {table_def['TableName']}...")
            dynamodb.create_table(**table_def)
            print(f"✓ Table {table_def['TableName']} created successfully")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                print(f"✓ Table {table_def['TableName']} already exists")
            else:
                print(f"✗ Error creating table {table_def['TableName']}: {e}")
    
    print("\n✓ All tables created successfully!")
    print("\nTable Summary:")
    print("- audit-users: Store user accounts and authentication data")
    print("- audit-documents: Store audit documentation")
    print("- audit-findings: Store audit findings and issues")
    print("- compliance-workflows: Store compliance workflow definitions")
    print("- compliance-tasks: Store compliance tasks and evidence")


if __name__ == "__main__":
    create_tables()
