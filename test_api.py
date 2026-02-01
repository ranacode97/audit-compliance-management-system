"""
API Testing Script
Quick tests to validate the API endpoints
"""

import requests
import json
from datetime import datetime, timedelta

# Base URL
BASE_URL = "http://localhost:8000"

# Colors for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
RESET = '\033[0m'
BLUE = '\033[94m'


def print_test(name, passed):
    """Print test result"""
    status = f"{GREEN}✓ PASSED{RESET}" if passed else f"{RED}✗ FAILED{RESET}"
    print(f"{status} - {name}")


def main():
    """Run API tests"""
    print(f"\n{BLUE}{'='*60}")
    print("Audit & Compliance API Tests")
    print(f"{'='*60}{RESET}\n")
    
    token = None
    audit_id = None
    workflow_id = None
    
    # Test 1: Health Check
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_test("Health Check", response.status_code == 200)
    except Exception as e:
        print_test("Health Check", False)
        print(f"Error: {e}")
        return
    
    # Test 2: Register User
    try:
        user_data = {
            "email": f"testuser_{datetime.now().timestamp()}@example.com",
            "full_name": "Test User",
            "password": "testpassword123",
            "role": "auditor"
        }
        response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
        print_test("User Registration", response.status_code == 200)
        if response.status_code == 200:
            token = response.json().get("token")
    except Exception as e:
        print_test("User Registration", False)
        print(f"Error: {e}")
        return
    
    # Test 3: Login
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            params={"email": user_data["email"], "password": user_data["password"]}
        )
        print_test("User Login", response.status_code == 200)
    except Exception as e:
        print_test("User Login", False)
    
    if not token:
        print(f"\n{RED}Cannot proceed without authentication token{RESET}")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test 4: Create Audit Document
    try:
        audit_data = {
            "title": "Test Audit - API Testing",
            "description": "Automated test audit",
            "audit_type": "Internal",
            "status": "draft",
            "priority": "medium",
            "department": "IT"
        }
        response = requests.post(f"{BASE_URL}/api/audits", json=audit_data, headers=headers)
        print_test("Create Audit Document", response.status_code == 201)
        if response.status_code == 201:
            audit_id = response.json().get("audit_id")
    except Exception as e:
        print_test("Create Audit Document", False)
        print(f"Error: {e}")
    
    # Test 5: List Audit Documents
    try:
        response = requests.get(f"{BASE_URL}/api/audits", headers=headers)
        print_test("List Audit Documents", response.status_code == 200 and len(response.json()) > 0)
    except Exception as e:
        print_test("List Audit Documents", False)
    
    # Test 6: Get Specific Audit
    if audit_id:
        try:
            response = requests.get(f"{BASE_URL}/api/audits/{audit_id}", headers=headers)
            print_test("Get Audit Document", response.status_code == 200)
        except Exception as e:
            print_test("Get Audit Document", False)
    
    # Test 7: Update Audit
    if audit_id:
        try:
            update_data = {"status": "in_progress"}
            response = requests.put(f"{BASE_URL}/api/audits/{audit_id}", json=update_data, headers=headers)
            print_test("Update Audit Document", response.status_code == 200)
        except Exception as e:
            print_test("Update Audit Document", False)
    
    # Test 8: Create Audit Finding
    if audit_id:
        try:
            finding_data = {
                "title": "Test Finding",
                "description": "This is a test finding",
                "severity": "medium",
                "category": "Control Weakness",
                "status": "open"
            }
            response = requests.post(
                f"{BASE_URL}/api/audits/{audit_id}/findings",
                json=finding_data,
                headers=headers
            )
            print_test("Create Audit Finding", response.status_code == 201)
        except Exception as e:
            print_test("Create Audit Finding", False)
    
    # Test 9: List Audit Findings
    if audit_id:
        try:
            response = requests.get(f"{BASE_URL}/api/audits/{audit_id}/findings", headers=headers)
            print_test("List Audit Findings", response.status_code == 200)
        except Exception as e:
            print_test("List Audit Findings", False)
    
    # Test 10: Create Compliance Workflow
    try:
        workflow_data = {
            "name": "Test Compliance Workflow",
            "description": "Automated test workflow",
            "regulation": "SOX",
            "frequency": "quarterly",
            "status": "active",
            "priority": "high"
        }
        response = requests.post(f"{BASE_URL}/api/workflows", json=workflow_data, headers=headers)
        print_test("Create Compliance Workflow", response.status_code == 201)
        if response.status_code == 201:
            workflow_id = response.json().get("workflow_id")
    except Exception as e:
        print_test("Create Compliance Workflow", False)
    
    # Test 11: List Compliance Workflows
    try:
        response = requests.get(f"{BASE_URL}/api/workflows", headers=headers)
        print_test("List Compliance Workflows", response.status_code == 200)
    except Exception as e:
        print_test("List Compliance Workflows", False)
    
    # Test 12: Create Compliance Task
    if workflow_id:
        try:
            task_data = {
                "title": "Test Task",
                "description": "This is a test task",
                "status": "todo",
                "priority": "medium",
                "evidence_required": True
            }
            response = requests.post(
                f"{BASE_URL}/api/workflows/{workflow_id}/tasks",
                json=task_data,
                headers=headers
            )
            print_test("Create Compliance Task", response.status_code == 201)
        except Exception as e:
            print_test("Create Compliance Task", False)
    
    # Test 13: Dashboard Statistics
    try:
        response = requests.get(f"{BASE_URL}/api/dashboard/stats", headers=headers)
        print_test("Dashboard Statistics", response.status_code == 200)
    except Exception as e:
        print_test("Dashboard Statistics", False)
    
    # Test 14: Recent Activity
    try:
        response = requests.get(f"{BASE_URL}/api/dashboard/recent-activity", headers=headers)
        print_test("Recent Activity", response.status_code == 200)
    except Exception as e:
        print_test("Recent Activity", False)
    
    # Test 15: Delete Audit
    if audit_id:
        try:
            response = requests.delete(f"{BASE_URL}/api/audits/{audit_id}", headers=headers)
            print_test("Delete Audit Document", response.status_code == 204)
        except Exception as e:
            print_test("Delete Audit Document", False)
    
    print(f"\n{BLUE}{'='*60}")
    print("Tests Complete!")
    print(f"{'='*60}{RESET}\n")


if __name__ == "__main__":
    print("\nMake sure the API is running at http://localhost:8000")
    print("Press Ctrl+C to cancel, or Enter to continue...")
    input()
    main()
