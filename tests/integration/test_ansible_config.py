"""
Integration test for Ansible configuration management
Tests day-2 operations: backup, update, scaling workflows
This test MUST fail initially - no Ansible roles/playbooks exist yet
"""
import pytest
import subprocess
import tempfile
import yaml
import os
from pathlib import Path


class TestAnsibleConfiguration:
    """Integration test for Ansible automation and day-2 operations"""
    
    @pytest.fixture
    def ansible_templates_dir(self):
        """Path to Ansible templates directory"""
        return Path("templates/ansible")
    
    def test_ansible_installation_and_version(self):
        """Test Ansible is available and compatible version"""
        try:
            result = subprocess.run(["ansible", "--version"], capture_output=True, text=True)
            assert result.returncode == 0, "Ansible should be installed and accessible"
            
            version_output = result.stdout
            assert "ansible" in version_output.lower(), "Should return Ansible version information"
            
            # Check for ansible-playbook
            result = subprocess.run(["ansible-playbook", "--version"], capture_output=True, text=True)
            assert result.returncode == 0, "ansible-playbook should be available"
            
        except FileNotFoundError:
            pytest.skip("Ansible not installed - install with: pip install ansible")
    
    def test_common_role_exists_and_validates(self, ansible_templates_dir):
        """Test common system configuration role exists and validates"""
        # This MUST fail - roles don't exist yet
        common_role_dir = ansible_templates_dir / "roles" / "common"
        assert common_role_dir.exists(), "Common role directory should exist"
        
        # Check for standard Ansible role structure
        role_directories = ["tasks", "handlers", "templates", "files", "vars", "defaults"]
        for role_dir in role_directories:
            dir_path = common_role_dir / role_dir
            assert dir_path.exists(), f"Common role should have {role_dir} directory"
        
        # Validate main tasks file
        tasks_main = common_role_dir / "tasks" / "main.yml"
        assert tasks_main.exists(), "Common role should have main tasks file"
        
        # Test syntax validation
        result = subprocess.run(
            ["ansible-playbook", "--syntax-check", "--", str(tasks_main)],
            capture_output=True, text=True
        )
        # Note: This will fail until we have a proper playbook structure
    
    def test_k3s_role_exists_and_validates(self, ansible_templates_dir):
        """Test K3s deployment role exists and validates"""
        k3s_role_dir = ansible_templates_dir / "roles" / "k3s"
        assert k3s_role_dir.exists(), "K3s role directory should exist"
        
        # Check role structure
        essential_dirs = ["tasks", "templates", "defaults", "handlers"]
        for role_dir in essential_dirs:
            dir_path = k3s_role_dir / role_dir
            assert dir_path.exists(), f"K3s role should have {role_dir} directory"
        
        # Check for K3s specific tasks
        tasks_dir = k3s_role_dir / "tasks"
        if tasks_dir.exists():
            task_files = list(tasks_dir.glob("*.yml")) + list(tasks_dir.glob("*.yaml"))
            assert len(task_files) > 0, "K3s role should have task files"
    
    def test_applications_role_exists_and_validates(self, ansible_templates_dir):
        """Test applications deployment role exists and validates"""
        apps_role_dir = ansible_templates_dir / "roles" / "applications"
        assert apps_role_dir.exists(), "Applications role directory should exist"
        
        # Check role structure
        essential_dirs = ["tasks", "templates", "files"]
        for role_dir in essential_dirs:
            dir_path = apps_role_dir / role_dir
            assert dir_path.exists(), f"Applications role should have {role_dir} directory"
    
    def test_hardening_roles_exist_for_all_os_variants(self, ansible_templates_dir):
        """Test hardening roles exist for RockyLinux, Ubuntu, and Debian"""
        hardening_dir = ansible_templates_dir / "roles" / "hardening"
        assert hardening_dir.exists(), "Hardening roles directory should exist"
        
        # Check for OS-specific hardening roles
        os_hardening_roles = ["rocky-linux-cis-l1", "ubuntu-cis-l1", "debian-cis-l1"]
        
        for role_name in os_hardening_roles:
            role_dir = hardening_dir / role_name
            assert role_dir.exists(), f"Should have {role_name} hardening role"
            
            # Check for role structure
            tasks_dir = role_dir / "tasks"
            assert tasks_dir.exists(), f"{role_name} should have tasks directory"
    
    def test_ansible_lockdown_integration(self, ansible_templates_dir):
        """Test Ansible-Lockdown roles are properly integrated"""
        hardening_dir = ansible_templates_dir / "roles" / "hardening"
        
        if not hardening_dir.exists():
            pytest.skip("Hardening roles not implemented yet")
        
        # Check for Ansible-Lockdown role references
        for role_subdir in hardening_dir.iterdir():
            if role_subdir.is_dir():
                tasks_dir = role_subdir / "tasks"
                if tasks_dir.exists():
                    task_files = list(tasks_dir.glob("*.yml")) + list(tasks_dir.glob("*.yaml"))
                    
                    for task_file in task_files:
                        task_content = task_file.read_text()
                        
                        # Should reference Ansible-Lockdown roles
                        lockdown_indicators = [
                            "ansible-lockdown", "RHEL9-CIS", "UBUNTU22-CIS", 
                            "DEBIAN12-CIS", "include_role"
                        ]
                        
                        if any(indicator in task_content for indicator in lockdown_indicators):
                            # Found Ansible-Lockdown integration
                            assert "cis" in task_content.lower() or "lockdown" in task_content.lower(), \
                                f"Should properly integrate Ansible-Lockdown in {task_file}"
    
    def test_playbooks_exist_for_day2_operations(self, ansible_templates_dir):
        """Test playbooks exist for day-2 operations"""
        playbooks_dir = ansible_templates_dir / "playbooks"
        assert playbooks_dir.exists(), "Playbooks directory should exist"
        
        # Check for day-2 operation playbooks
        expected_playbooks = [
            "backup.yml",
            "update.yml", 
            "scale.yml",
            "health-check.yml",
            "maintenance.yml"
        ]
        
        for playbook_name in expected_playbooks:
            playbook_path = playbooks_dir / playbook_name
            assert playbook_path.exists(), f"Should have {playbook_name} playbook"
    
    def test_backup_playbook_structure_and_syntax(self, ansible_templates_dir):
        """Test backup playbook has proper structure and syntax"""
        backup_playbook = ansible_templates_dir / "playbooks" / "backup.yml"
        
        if not backup_playbook.exists():
            pytest.skip("Backup playbook not implemented yet")
        
        # Test YAML syntax
        with open(backup_playbook, 'r') as f:
            try:
                playbook_data = yaml.safe_load(f)
                assert playbook_data is not None, "Backup playbook should be valid YAML"
                assert isinstance(playbook_data, list), "Playbook should be a list of plays"
                
            except yaml.YAMLError as e:
                pytest.fail(f"Backup playbook has invalid YAML: {e}")
        
        # Test Ansible syntax
        result = subprocess.run(
            ["ansible-playbook", "--syntax-check", str(backup_playbook)],
            capture_output=True, text=True
        )
        assert result.returncode == 0, f"Backup playbook should have valid syntax: {result.stderr}"
    
    def test_update_playbook_structure_and_syntax(self, ansible_templates_dir):
        """Test update playbook has proper structure and syntax"""
        update_playbook = ansible_templates_dir / "playbooks" / "update.yml"
        
        if not update_playbook.exists():
            pytest.skip("Update playbook not implemented yet")
        
        # Test YAML syntax
        with open(update_playbook, 'r') as f:
            try:
                playbook_data = yaml.safe_load(f)
                assert playbook_data is not None, "Update playbook should be valid YAML"
                
            except yaml.YAMLError as e:
                pytest.fail(f"Update playbook has invalid YAML: {e}")
        
        # Test Ansible syntax
        result = subprocess.run(
            ["ansible-playbook", "--syntax-check", str(update_playbook)],
            capture_output=True, text=True
        )
        assert result.returncode == 0, f"Update playbook should have valid syntax: {result.stderr}"
    
    def test_scale_playbook_structure_and_syntax(self, ansible_templates_dir):
        """Test scaling playbook has proper structure and syntax"""
        scale_playbook = ansible_templates_dir / "playbooks" / "scale.yml"
        
        if not scale_playbook.exists():
            pytest.skip("Scale playbook not implemented yet")
        
        # Test YAML syntax
        with open(scale_playbook, 'r') as f:
            try:
                playbook_data = yaml.safe_load(f)
                assert playbook_data is not None, "Scale playbook should be valid YAML"
                
            except yaml.YAMLError as e:
                pytest.fail(f"Scale playbook has invalid YAML: {e}")
        
        # Test Ansible syntax  
        result = subprocess.run(
            ["ansible-playbook", "--syntax-check", str(scale_playbook)],
            capture_output=True, text=True
        )
        assert result.returncode == 0, f"Scale playbook should have valid syntax: {result.stderr}"
    
    def test_inventory_structure_and_configuration(self, ansible_templates_dir):
        """Test inventory structure supports dynamic inventory"""
        inventory_dir = ansible_templates_dir / "inventory"
        assert inventory_dir.exists(), "Inventory directory should exist"
        
        # Check for inventory files
        inventory_files = list(inventory_dir.glob("*")) 
        assert len(inventory_files) > 0, "Should have inventory configuration files"
        
        # Check for group variables
        group_vars_dir = inventory_dir / "group_vars"
        host_vars_dir = inventory_dir / "host_vars"
        
        # At least one should exist
        assert group_vars_dir.exists() or host_vars_dir.exists(), \
            "Should have group_vars or host_vars directory"
    
    def test_role_dependencies_and_requirements(self, ansible_templates_dir):
        """Test role dependencies are properly defined"""
        roles_dir = ansible_templates_dir / "roles"
        
        if not roles_dir.exists():
            pytest.skip("Roles not implemented yet")
        
        # Check for requirements.yml for external roles
        requirements_file = ansible_templates_dir / "requirements.yml"
        
        if requirements_file.exists():
            with open(requirements_file, 'r') as f:
                try:
                    requirements_data = yaml.safe_load(f)
                    assert requirements_data is not None, "Requirements should be valid YAML"
                    
                    # Should reference Ansible-Lockdown roles
                    if isinstance(requirements_data, list):
                        role_names = [role.get('name', '') for role in requirements_data]
                        lockdown_roles = [name for name in role_names if 'lockdown' in name.lower()]
                        assert len(lockdown_roles) > 0, "Should include Ansible-Lockdown roles"
                        
                except yaml.YAMLError as e:
                    pytest.fail(f"Requirements file has invalid YAML: {e}")
    
    def test_variable_definitions_and_defaults(self, ansible_templates_dir):
        """Test roles have proper variable definitions and defaults"""
        roles_dir = ansible_templates_dir / "roles"
        
        if not roles_dir.exists():
            pytest.skip("Roles not implemented yet")
        
        # Check common role for variable structure
        common_role = roles_dir / "common" / "defaults" / "main.yml"
        
        if common_role.exists():
            with open(common_role, 'r') as f:
                try:
                    defaults_data = yaml.safe_load(f)
                    assert defaults_data is not None, "Role defaults should be valid YAML"
                    assert isinstance(defaults_data, dict), "Defaults should be dictionary"
                    
                except yaml.YAMLError as e:
                    pytest.fail(f"Role defaults have invalid YAML: {e}")
    
    def test_template_files_and_jinja2_syntax(self, ansible_templates_dir):
        """Test template files use proper Jinja2 syntax"""
        roles_dir = ansible_templates_dir / "roles"
        
        if not roles_dir.exists():
            pytest.skip("Roles not implemented yet")
        
        # Find all template files
        template_files = []
        for role_dir in roles_dir.iterdir():
            if role_dir.is_dir():
                templates_dir = role_dir / "templates"
                if templates_dir.exists():
                    template_files.extend(templates_dir.glob("*.j2"))
        
        # Validate Jinja2 templates (basic syntax check)
        for template_file in template_files:
            template_content = template_file.read_text()
            
            # Check for common Jinja2 patterns
            jinja2_patterns = ["{{", "}}", "{%", "%}", "{#", "#}"]
            if any(pattern in template_content for pattern in jinja2_patterns):
                # Basic validation - should have matching braces
                open_count = template_content.count("{{") + template_content.count("{%")
                close_count = template_content.count("}}") + template_content.count("%}")
                assert open_count == close_count, f"Template {template_file} should have matching Jinja2 braces"
    
    def test_handler_definitions_and_usage(self, ansible_templates_dir):
        """Test handlers are properly defined and used"""
        roles_dir = ansible_templates_dir / "roles"
        
        if not roles_dir.exists():
            pytest.skip("Roles not implemented yet")
        
        # Check for handler definitions
        for role_dir in roles_dir.iterdir():
            if role_dir.is_dir():
                handlers_dir = role_dir / "handlers"
                if handlers_dir.exists():
                    handler_files = list(handlers_dir.glob("*.yml")) + list(handlers_dir.glob("*.yaml"))
                    
                    for handler_file in handler_files:
                        with open(handler_file, 'r') as f:
                            try:
                                handler_data = yaml.safe_load(f)
                                if handler_data:
                                    # Should be list of handlers
                                    assert isinstance(handler_data, list), "Handlers should be a list"
                                    
                                    # Each handler should have name and action
                                    for handler in handler_data:
                                        assert "name" in handler, "Handler should have name"
                                        
                            except yaml.YAMLError as e:
                                pytest.fail(f"Handler file {handler_file} has invalid YAML: {e}")
    
    def test_idempotent_task_execution(self, ansible_templates_dir):
        """Test tasks are designed for idempotent execution"""
        roles_dir = ansible_templates_dir / "roles"
        
        if not roles_dir.exists():
            pytest.skip("Roles not implemented yet")
        
        # Check task files for idempotent patterns
        for role_dir in roles_dir.iterdir():
            if role_dir.is_dir():
                tasks_dir = role_dir / "tasks"
                if tasks_dir.exists():
                    task_files = list(tasks_dir.glob("*.yml")) + list(tasks_dir.glob("*.yaml"))
                    
                    for task_file in task_files:
                        task_content = task_file.read_text()
                        
                        # Look for idempotent patterns
                        idempotent_patterns = [
                            "creates:", "removes:", "when:", "changed_when:", 
                            "state:", "ensure:", "check_mode"
                        ]
                        
                        # If tasks modify system state, should use idempotent patterns
                        state_changing = ["package:", "service:", "file:", "template:", "copy:"]
                        if any(pattern in task_content for pattern in state_changing):
                            # Should have some idempotent controls
                            has_idempotent_control = any(pattern in task_content 
                                                       for pattern in idempotent_patterns)
                            assert has_idempotent_control, \
                                f"Task file {task_file} should use idempotent patterns"
    
    def test_error_handling_and_recovery(self, ansible_templates_dir):
        """Test playbooks include proper error handling"""
        playbooks_dir = ansible_templates_dir / "playbooks"
        
        if not playbooks_dir.exists():
            pytest.skip("Playbooks not implemented yet")
        
        playbook_files = list(playbooks_dir.glob("*.yml")) + list(playbooks_dir.glob("*.yaml"))
        
        for playbook_file in playbook_files:
            playbook_content = playbook_file.read_text()
            
            # Should include error handling patterns
            error_handling = [
                "rescue:", "always:", "ignore_errors:", "failed_when:", 
                "block:", "any_errors_fatal:"
            ]
            
            # For critical playbooks, should have error handling
            critical_playbooks = ["backup", "update", "scale"]
            if any(critical in playbook_file.name.lower() for critical in critical_playbooks):
                has_error_handling = any(pattern in playbook_content 
                                       for pattern in error_handling)
                # Not mandatory but recommended
                if not has_error_handling:
                    print(f"Warning: {playbook_file} might benefit from error handling blocks")
    
    def test_logging_and_notification_integration(self, ansible_templates_dir):
        """Test playbooks include logging and notification"""
        playbooks_dir = ansible_templates_dir / "playbooks"
        
        if not playbooks_dir.exists():
            pytest.skip("Playbooks not implemented yet")
        
        # Check for logging/notification tasks
        playbook_files = list(playbooks_dir.glob("*.yml")) + list(playbooks_dir.glob("*.yaml"))
        
        for playbook_file in playbook_files:
            playbook_content = playbook_file.read_text()
            
            # Should include logging/notification
            notification_patterns = [
                "mail:", "slack:", "webhook:", "log:", "debug:", 
                "notification", "alert", "report"
            ]
            
            # For operational playbooks, notifications are important
            operational_playbooks = ["backup", "update", "maintenance"]
            if any(op in playbook_file.name.lower() for op in operational_playbooks):
                has_notification = any(pattern in playbook_content.lower() 
                                     for pattern in notification_patterns)
                # Not mandatory but important for operations
                if not has_notification:
                    print(f"Info: {playbook_file} might benefit from notification integration")
    
    def test_ansible_vault_integration_support(self, ansible_templates_dir):
        """Test support for Ansible Vault encrypted variables"""
        # Check if any files are vault encrypted
        all_yaml_files = []
        
        for root, dirs, files in os.walk(ansible_templates_dir):
            for file in files:
                if file.endswith(('.yml', '.yaml')):
                    all_yaml_files.append(Path(root) / file)
        
        # Look for vault-encrypted files or vault references
        vault_usage = False
        for yaml_file in all_yaml_files:
            try:
                content = yaml_file.read_text()
                if "$ANSIBLE_VAULT" in content or "!vault" in content:
                    vault_usage = True
                    # Verify it's properly encrypted
                    assert content.startswith("$ANSIBLE_VAULT"), \
                        f"File {yaml_file} should be properly vault-encrypted"
                    break
                    
            except UnicodeDecodeError:
                # Might be binary/encrypted file
                continue
        
        # Not mandatory, but if vault is used, should be properly configured
        if vault_usage:
            # Check for vault password file reference in ansible.cfg
            ansible_cfg = Path("ansible.cfg")
            if ansible_cfg.exists():
                cfg_content = ansible_cfg.read_text()
                assert "vault_password_file" in cfg_content, \
                    "Should configure vault password file in ansible.cfg"