#!/usr/bin/env python3
"""
Test runner script for Employee Productivity Tracker.
"""

import subprocess
import sys
import argparse


def run_command(command, description):
    """Run a command and handle the result."""
    print(f"\n{'='*60}")
    print(f"🧪 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Warnings:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Run tests for Employee Productivity Tracker")
    parser.add_argument("--all", action="store_true", help="Run all tests")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--coverage", action="store_true", help="Run tests with coverage report")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--file", type=str, help="Run specific test file")
    parser.add_argument("--method", type=str, help="Run specific test method")
    
    args = parser.parse_args()
    
    # Base pytest command
    base_cmd = ".venv\\Scripts\\python.exe -m pytest"
    
    if args.verbose:
        base_cmd += " -v"
    
    success = True
    
    if args.coverage:
        cmd = f"{base_cmd} tests/ --cov=app --cov-report=html --cov-report=term"
        success = run_command(cmd, "Running Tests with Coverage")
        
    elif args.unit:
        cmd = f"{base_cmd} tests/ -m unit"
        success = run_command(cmd, "Running Unit Tests")
        
    elif args.integration:
        cmd = f"{base_cmd} tests/ -m integration"
        success = run_command(cmd, "Running Integration Tests")
        
    elif args.file:
        cmd = f"{base_cmd} tests/{args.file}"
        success = run_command(cmd, f"Running Tests in {args.file}")
        
    elif args.method:
        cmd = f"{base_cmd} -k {args.method}"
        success = run_command(cmd, f"Running Test Method: {args.method}")
        
    elif args.all or not any([args.unit, args.integration, args.coverage, args.file, args.method]):
        # Run all test categories
        commands = [
            (f"{base_cmd} tests/test_main.py", "Main Application Tests"),
            (f"{base_cmd} tests/test_employee.py", "Employee Tests"),
            (f"{base_cmd} tests/test_task.py", "Task Tests"),
            (f"{base_cmd} tests/test_integration.py", "Integration Tests"),
        ]
        
        for cmd, description in commands:
            if not run_command(cmd, description):
                success = False
                break
    
    print(f"\n{'='*60}")
    if success:
        print("✅ All tests completed successfully!")
        print("\nTo run tests manually:")
        print("  pytest tests/ -v                    # All tests")
        print("  pytest tests/test_employee.py -v    # Employee tests")
        print("  pytest tests/test_task.py -v        # Task tests")
        print("  pytest tests/ --cov=app             # With coverage")
    else:
        print("❌ Some tests failed!")
        sys.exit(1)
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
