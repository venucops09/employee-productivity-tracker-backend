# Employee Productivity Tracker

A comprehensive FastAPI application for tracking employee productivity and task management.

## Features

- **Employee Management**: Complete CRUD operations for employees
- **Organizational Hierarchy**: Manager-employee relationships with reporting structure
- **Project Management**: Track which employees are working on which projects
- **Task Management**: Assign, track, and manage tasks with status updates
- **Time Tracking**: Track hours worked and estimated hours for each task
- **Productivity Analytics**: Get hours summaries and productivity metrics
- **RESTful API**: Clean and intuitive API endpoints
- **Database Integration**: SQLAlchemy ORM with PostgreSQL database
- **Data Validation**: Pydantic schemas for request/response validation
- **Interactive Documentation**: Automatic OpenAPI/Swagger documentation

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
uvicorn app.main:app --reload
```

3. Access the API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Employee Endpoints

- `POST /employees/` - Add a new employee (with optional manager and project)
- `GET /employees/` - List all employees (with pagination)
- `GET /employees/{id}` - Get employee by ID (includes manager and subordinates)
- `PUT /employees/{id}` - Update employee details (including manager assignment)
- `DELETE /employees/{id}` - Delete employee
- `GET /employees/{id}/subordinates` - Get all employees reporting to a manager
- `GET /employees/by-project/{project_name}` - Get all employees on a project

### Task Endpoints

- `POST /tasks/` - Create/assign a new task (with hours estimation)
- `GET /tasks/` - List all tasks (with filters for employee_id and status)
- `GET /tasks/{id}` - Get task by ID (includes hours worked)
- `PUT /tasks/{id}` - Update task status and details (including hours)
- `DELETE /tasks/{id}` - Delete task
- `PUT /tasks/{id}/hours` - Add hours worked to a task
- `GET /tasks/employee/{employee_id}/hours-summary` - Get productivity summary

## Database Schema

### Employee Table
- `id`: Primary key
- `name`: Employee name
- `email`: Unique email address
- `department`: Department name
- `position`: Job position
- `project`: Current project assignment (optional)
- `manager_id`: Foreign key to manager employee (optional, self-referencing)
- `created_at`: Record creation timestamp
- `updated_at`: Record update timestamp

### Task Table
- `id`: Primary key
- `title`: Task title
- `description`: Optional task description
- `status`: Task status (PENDING, IN_PROGRESS, COMPLETED, CANCELLED)
- `priority`: Task priority (LOW, MEDIUM, HIGH, URGENT)
- `due_date`: Optional due date
- `hours_worked`: Total hours worked on the task (default: 0.0)
- `estimated_hours`: Estimated hours to complete (optional)
- `employee_id`: Foreign key to employee
- `created_at`: Record creation timestamp
- `updated_at`: Record update timestamp
- `completed_at`: Task completion timestamp

## Example Usage

### Create a Manager
```bash
curl -X POST "http://localhost:8000/employees/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Alice Johnson",
       "email": "alice.johnson@company.com",
       "department": "Engineering",
       "position": "Engineering Manager",
       "project": "Platform Development"
     }'
```

### Create an Employee with Manager
```bash
curl -X POST "http://localhost:8000/employees/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "John Doe",
       "email": "john.doe@company.com",
       "department": "Engineering",
       "position": "Software Developer",
       "project": "Authentication System",
       "manager_id": 1
     }'
```

### Assign a Task with Hours Estimation
```bash
curl -X POST "http://localhost:8000/tasks/" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Implement user authentication",
       "description": "Add JWT-based authentication to the API",
       "priority": "HIGH",
       "employee_id": 2,
       "estimated_hours": 16.0,
       "hours_worked": 0.0
     }'
```

### Add Hours Worked to Task
```bash
curl -X PUT "http://localhost:8000/tasks/1/hours" \
     -H "Content-Type: application/json" \
     -d '{
       "hours_to_add": 4.5
     }'
```

### Get Employee Hours Summary
```bash
curl -X GET "http://localhost:8000/tasks/employee/2/hours-summary"
```

### Get Manager's Subordinates
```bash
curl -X GET "http://localhost:8000/employees/1/subordinates"
```

### Get Employees by Project
```bash
curl -X GET "http://localhost:8000/employees/by-project/Authentication%20System"
```

## Project Structure

```
app/
├── __init__.py
├── main.py              # FastAPI application entry point
├── database.py          # Database configuration
├── models/              # SQLAlchemy models
│   ├── __init__.py
│   ├── employee.py      # Employee model
│   └── task.py          # Task model
├── schemas/             # Pydantic schemas
│   ├── __init__.py
│   ├── employee.py      # Employee schemas
│   └── task.py          # Task schemas
├── routers/             # API route handlers
│   ├── __init__.py
│   ├── employee.py      # Employee endpoints
│   └── task.py          # Task endpoints
└── services/            # Business logic (for future expansion)
    └── __init__.py
```

## Development

The application uses:
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM
- **Pydantic**: Data validation using Python type annotations
- **Uvicorn**: ASGI server for running the application

Database file (`employees.db`) will be created automatically when you first run the application.

## Testing

The project includes a comprehensive test suite with unit tests, integration tests, and API endpoint tests.

### Run All Tests
```bash
# Simple test run
pytest tests/ -v

# Run with our test runner script
python run_tests.py --all

# Run with coverage report
pytest tests/ --cov=app --cov-report=html
```

### Run Specific Tests
```bash
# Employee tests only
pytest tests/test_employee.py -v

# Task tests only  
pytest tests/test_task.py -v

# Integration tests only
pytest tests/test_integration.py -v

# Specific test method
pytest tests/test_employee.py::TestEmployeeEndpoints::test_create_employee_success -v
```

### Test Categories
- **Unit Tests**: Test individual models and functions
- **API Tests**: Test all CRUD endpoints for employees and tasks
- **Integration Tests**: Test complete workflows and business logic
- **Error Handling**: Test validation and error conditions

### Test Coverage
The test suite covers:
- ✅ All Employee CRUD operations
- ✅ All Task CRUD operations  
- ✅ Data validation and error handling
- ✅ Employee-Task relationships
- ✅ Complete workflow scenarios
- ✅ Edge cases and error conditions

See `tests/README.md` for detailed testing documentation.
