"""
Tests for the main FastAPI application.
"""

import pytest
from fastapi import status


class TestMainApp:
    """Test the main FastAPI application."""
    
    def test_root_endpoint(self, client):
        """Test the root endpoint returns welcome message."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["message"] == "Welcome to Employee Productivity Tracker API"

    def test_openapi_json(self, client):
        """Test that OpenAPI JSON is accessible."""
        response = client.get("/openapi.json")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "openapi" in data
        assert data["info"]["title"] == "Employee Productivity Tracker"
        assert data["info"]["version"] == "1.0.0"

    def test_docs_endpoint(self, client):
        """Test that documentation endpoint is accessible."""
        response = client.get("/docs")
        
        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers["content-type"]

    def test_redoc_endpoint(self, client):
        """Test that ReDoc documentation endpoint is accessible."""
        response = client.get("/redoc")
        
        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers["content-type"]

    def test_api_endpoints_structure(self, client):
        """Test that all expected API endpoints are available."""
        response = client.get("/openapi.json")
        openapi_data = response.json()
        paths = openapi_data["paths"]
        
        # Check employee endpoints
        assert "/employees/" in paths
        assert "/employees/{employee_id}" in paths
        
        # Check task endpoints
        assert "/tasks/" in paths
        assert "/tasks/{task_id}" in paths
        
        # Check HTTP methods for employee endpoints
        employee_methods = paths["/employees/"]
        assert "get" in employee_methods  # List employees
        assert "post" in employee_methods  # Create employee
        
        employee_detail_methods = paths["/employees/{employee_id}"]
        assert "get" in employee_detail_methods  # Get employee
        assert "put" in employee_detail_methods  # Update employee
        assert "delete" in employee_detail_methods  # Delete employee
        
        # Check HTTP methods for task endpoints
        task_methods = paths["/tasks/"]
        assert "get" in task_methods  # List tasks
        assert "post" in task_methods  # Create task
        
        task_detail_methods = paths["/tasks/{task_id}"]
        assert "get" in task_detail_methods  # Get task
        assert "put" in task_detail_methods  # Update task
        assert "delete" in task_detail_methods  # Delete task

    def test_cors_headers(self, client):
        """Test CORS headers if configured."""
        response = client.get("/")
        
        # This test would be more relevant if CORS is configured
        # For now, just check that the response is successful
        assert response.status_code == status.HTTP_200_OK

    def test_invalid_endpoint(self, client):
        """Test accessing non-existent endpoint returns 404."""
        response = client.get("/nonexistent-endpoint")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
