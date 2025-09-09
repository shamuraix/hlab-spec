#!/usr/bin/env python3
"""
TDD Validation Script
Validates that our tests are properly designed to fail without implementation
"""

import os
import sys
from pathlib import Path


def validate_contract_tests():
    """Validate contract tests are designed to fail"""
    print("🧪 Validating Contract Tests...")
    
    # Check that API endpoints don't exist
    api_modules = [
        "src.services.template_catalog_service",
        "src.services.deployment_service",
        "src.services.validation_service"
    ]
    
    for module in api_modules:
        module_path = Path(module.replace(".", "/") + ".py")
        if module_path.exists():
            print(f"❌ FAIL: {module_path} exists - contract tests might pass prematurely")
            return False
        else:
            print(f"✅ PASS: {module_path} doesn't exist - contract tests will fail correctly")
    
    return True


def validate_integration_tests():
    """Validate integration tests are designed to fail"""
    print("\n🧪 Validating Integration Tests...")
    
    # Check that CLI tools don't exist
    cli_tools = [
        "src/cli/deploy_stack.py",
        "src/cli/manage_infrastructure.py", 
        "src/cli/template_generator.py"
    ]
    
    for tool in cli_tools:
        tool_path = Path(tool)
        if tool_path.exists():
            print(f"❌ FAIL: {tool_path} exists - integration tests might pass prematurely")
            return False
        else:
            print(f"✅ PASS: {tool_path} doesn't exist - integration tests will fail correctly")
    
    # Check that infrastructure templates don't exist
    template_files = [
        "templates/packer/base-images/rockylinux-9/rockylinux-9.pkr.hcl",
        "templates/opentofu/modules/proxmox-vm/main.tf",
        "templates/ansible/roles/common/tasks/main.yml"
    ]
    
    for template in template_files:
        template_path = Path(template)
        if template_path.exists():
            print(f"❌ FAIL: {template_path} exists - integration tests might pass prematurely")
            return False
        else:
            print(f"✅ PASS: {template_path} doesn't exist - integration tests will fail correctly")
    
    return True


def validate_data_models():
    """Validate data models don't exist yet"""
    print("\n🧪 Validating Data Models...")
    
    model_files = [
        "src/models/infrastructure_template.py",
        "src/models/deployment.py",
        "src/models/configuration_parameter.py",
        "src/models/operational_workflow.py",
        "src/models/template_catalog.py"
    ]
    
    for model in model_files:
        model_path = Path(model)
        if model_path.exists():
            print(f"❌ FAIL: {model_path} exists - model tests might pass prematurely")
            return False
        else:
            print(f"✅ PASS: {model_path} doesn't exist - model tests will fail correctly")
    
    return True


def check_test_file_quality():
    """Check that test files are properly structured"""
    print("\n🧪 Validating Test File Quality...")
    
    test_files = [
        "tests/contract/test_template_catalog_api.py",
        "tests/contract/test_template_validation.py", 
        "tests/contract/test_deployment_api.py",
        "tests/integration/test_monitoring_deployment.py",
        "tests/integration/test_packer_build.py",
        "tests/integration/test_opentofu_deploy.py",
        "tests/integration/test_ansible_config.py"
    ]
    
    for test_file in test_files:
        test_path = Path(test_file)
        if not test_path.exists():
            print(f"❌ FAIL: {test_path} doesn't exist - test not created")
            return False
        
        # Check file has content
        if test_path.stat().st_size == 0:
            print(f"❌ FAIL: {test_path} is empty")
            return False
        
        # Check for test class/function definitions
        content = test_path.read_text()
        if "def test_" not in content and "class Test" not in content:
            print(f"❌ FAIL: {test_path} doesn't contain test definitions")
            return False
        
        # Check for assertion statements
        if "assert " not in content:
            print(f"❌ FAIL: {test_path} doesn't contain assertions")
            return False
        
        print(f"✅ PASS: {test_path} is properly structured with tests and assertions")
    
    return True


def main():
    """Main TDD validation function"""
    print("🚀 Starting TDD Validation...")
    print("=" * 60)
    
    validations = [
        validate_contract_tests,
        validate_integration_tests, 
        validate_data_models,
        check_test_file_quality
    ]
    
    all_passed = True
    for validation in validations:
        if not validation():
            all_passed = False
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("✅ TDD VALIDATION PASSED!")
        print("All tests are properly designed to fail without implementation.")
        print("Implementation can now begin following RED-GREEN-REFACTOR cycle.")
        return 0
    else:
        print("❌ TDD VALIDATION FAILED!")
        print("Some tests might pass prematurely. Fix issues before implementation.")
        return 1


if __name__ == "__main__":
    sys.exit(main())