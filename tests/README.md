# Employee Productivity Tracker - Test Suite

This directory contains comprehensive tests for the Employee Productivity Tracker API.

## Test Structure

```
tests/
├── __init__.py              # Test package initialization
├── conftest.py              # Pytest configuration and fixtures
├── test_main.py             # Main application tests
├── test_employee.py         # Employee model and endpoint tests
├── test_task.py             # Task model and endpoint tests
├── test_integration.py      # Integration and workflow tests
└── README.md               # This file
```

## Test Categories

### 1. Unit Tests (`@pytest.mark.unit`)
- **Employee Model Tests**: Test SQLAlchemy Employee model functionality
- **Task Model Tests**: Test SQLAlchemy Task model functionality
- **Schema Validation**: Test Pydantic schema validation

### 2. API Endpoint Tests
- **Employee Endpoints**: Complete CRUD operations testing
- **Task Endpoints**: Complete CRUD operations testing
- **Error Handling**: Test various error conditions and edge cases
- **Data Validation**: Test input validation and error responses

### 3. Integration Tests (`@pytest.mark.integration`)
- **Complete Workflows**: Test end-to-end user scenarios
- **Employee-Task Relationships**: Test cascading operations
- **Task Reassignment**: Test moving tasks between employees
- **Productivity Tracking**: Test realistic team scenarios

## Test Fixtures

### Database Fixtures
- `db_session`: Fresh database session for each test
- `client`: FastAPI test client with dependency overrides

### Data Fixtures
- `sample_employee_data`: Standard employee data for testing
- `sample_task_data`: Standard task data for testing
- `create_employee`: Pre-created employee in database
- `create_task`: Pre-created task in database

## Running Tests

### Run All Tests
```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Run Specific Test Categories
```bash
# Run only unit tests
pytest tests/ -m unit -v

# Run only integration tests
pytest tests/ -m integration -v

# Run only slow tests
pytest tests/ -m slow -v
```

### Run Specific Test Files
```bash
# Test employee functionality
pytest tests/test_employee.py -v

# Test task functionality
pytest tests/test_task.py -v

# Test main application
pytest tests/test_main.py -v

# Test integration workflows
pytest tests/test_integration.py -v
```

### Run Specific Test Methods
```bash
# Test specific employee endpoint
pytest tests/test_employee.py::TestEmployeeEndpoints::test_create_employee_success -v

# Test specific integration workflow
pytest tests/test_integration.py::TestEmployeeTaskWorkflow::test_complete_employee_lifecycle -v
```

## Test Database

Tests use an **in-memory SQLite database** for fast execution and isolation:
- Each test gets a fresh database session
- Tables are created and dropped for each test
- No interference between tests
- Fast execution (no I/O overhead)

## Test Coverage

The test suite covers:

### Employee Endpoints
- ✅ POST /employees/ (Create employee)
- ✅ GET /employees/ (List employees with pagination)
- ✅ GET /employees/{id} (Get employee by ID)
- ✅ PUT /employees/{id} (Update employee)
- ✅ DELETE /employees/{id} (Delete employee)

### Task Endpoints
- ✅ POST /tasks/ (Create task)
- ✅ GET /tasks/ (List tasks with filters)
- ✅ GET /tasks/{id} (Get task by ID)
- ✅ PUT /tasks/{id} (Update task)
- ✅ DELETE /tasks/{id} (Delete task)

### Error Conditions
- ✅ Duplicate email validation
- ✅ Non-existent resource handling (404)
- ✅ Invalid data validation (422)
- ✅ Foreign key constraints
- ✅ Cascade delete operations

### Integration Scenarios
- ✅ Complete employee lifecycle
- ✅ Complete task lifecycle
- ✅ Employee with multiple tasks
- ✅ Task reassignment between employees
- ✅ Team productivity tracking
- ✅ Cascade delete (employee → tasks)

## Test Data

### Sample Employee Data
```python
{
    "name": "John Doe",
    "email": "john.doe@company.com",
    "department": "Engineering",
    "position": "Software Developer",
    "salary": 75000.0
}
```

### Sample Task Data
```python
{
    "title": "Implement user authentication",
    "description": "Add JWT-based authentication to the API",
    "priority": "high",
    "employee_id": 1
}
```

## Continuous Integration

Add this to your CI/CD pipeline:

```yaml
# GitHub Actions example
- name: Run Tests
  run: |
    pip install -r requirements.txt
    pytest tests/ -v --cov=app --cov-report=xml

- name: Upload Coverage
  uses: codecov/codecov-action@v1
  with:
    file: ./coverage.xml
```

## Writing New Tests

### Test Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`

### Example Test Structure
```python
class TestNewFeature:
    """Test new feature functionality."""
    
    def test_feature_success(self, client, sample_data):
        """Test successful feature operation."""
        response = client.post("/new-endpoint/", json=sample_data)
        assert response.status_code == 201
        
    def test_feature_validation_error(self, client):
        """Test feature validation error handling."""
        response = client.post("/new-endpoint/", json={})
        assert response.status_code == 422
```

### Best Practices
1. **Arrange-Act-Assert**: Structure tests clearly
2. **Descriptive Names**: Use clear, descriptive test names
3. **Single Responsibility**: One test per behavior
4. **Use Fixtures**: Leverage pytest fixtures for setup
5. **Test Edge Cases**: Include error conditions and edge cases
6. **Independent Tests**: Tests should not depend on each other

## Troubleshooting

### Common Issues

**Import Errors**
```bash
# Make sure you're in the project root
cd /path/to/employee-productivity-tracker
pytest tests/
```

**Database Errors**
```bash
# Clear pytest cache
pytest --cache-clear tests/
```

**Dependency Issues**
```bash
# Reinstall test dependencies
pip install pytest pytest-asyncio httpx
```

### Debug Mode
```bash
# Run with verbose output and stop on first failure
pytest tests/ -v -x

# Run with pdb debugger
pytest tests/ --pdb
```
