"""
Integration test for OpenTofu infrastructure provisioning
Tests VM provisioning, K3s cluster deployment, and networking setup
This test MUST fail initially - no OpenTofu modules exist yet
"""
import pytest
import subprocess
import json
import tempfile
import os
from pathlib import Path


class TestOpenTofuDeployment:
    """Integration test for OpenTofu infrastructure provisioning workflow"""
    
    @pytest.fixture
    def opentofu_modules_dir(self):
        """Path to OpenTofu modules directory"""
        return Path("templates/opentofu")
    
    def test_opentofu_installation_and_version(self):
        """Test OpenTofu is available and compatible version"""
        try:
            result = subprocess.run(["tofu", "version"], capture_output=True, text=True)
            assert result.returncode == 0, "OpenTofu should be installed and accessible"
            
            version_output = result.stdout
            assert "OpenTofu v" in version_output, "Should return OpenTofu version information"
            
        except FileNotFoundError:
            # Fallback to terraform for compatibility
            try:
                result = subprocess.run(["terraform", "version"], capture_output=True, text=True)
                assert result.returncode == 0, "Terraform/OpenTofu should be installed"
                
            except FileNotFoundError:
                pytest.skip("Neither OpenTofu nor Terraform installed - install OpenTofu from: https://opentofu.org/docs/intro/install/")
    
    def test_proxmox_vm_module_exists(self, opentofu_modules_dir):
        """Test Proxmox VM module exists and validates"""
        # This MUST fail - module doesn't exist yet
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        assert proxmox_module_dir.exists(), "Proxmox VM module directory should exist"
        
        # Check for Terraform/OpenTofu files
        tf_files = list(proxmox_module_dir.glob("*.tf"))
        assert len(tf_files) > 0, "Should have at least one .tf file"
        
        # Validate module syntax
        result = subprocess.run(
            ["tofu", "validate"] if self._tofu_available() else ["terraform", "validate"],
            capture_output=True, text=True, cwd=str(proxmox_module_dir)
        )
        assert result.returncode == 0, f"Proxmox VM module should be valid: {result.stderr}"
    
    def test_k3s_cluster_module_exists(self, opentofu_modules_dir):
        """Test K3s cluster module exists and validates"""
        k3s_module_dir = opentofu_modules_dir / "modules" / "k3s-cluster"
        assert k3s_module_dir.exists(), "K3s cluster module directory should exist"
        
        tf_files = list(k3s_module_dir.glob("*.tf"))
        assert len(tf_files) > 0, "Should have at least one .tf file"
        
        # Validate module syntax
        result = subprocess.run(
            ["tofu", "validate"] if self._tofu_available() else ["terraform", "validate"],
            capture_output=True, text=True, cwd=str(k3s_module_dir)
        )
        assert result.returncode == 0, f"K3s cluster module should be valid: {result.stderr}"
    
    def test_networking_module_exists(self, opentofu_modules_dir):
        """Test networking module exists and validates"""
        networking_module_dir = opentofu_modules_dir / "modules" / "networking"
        assert networking_module_dir.exists(), "Networking module directory should exist"
        
        tf_files = list(networking_module_dir.glob("*.tf"))
        assert len(tf_files) > 0, "Should have at least one .tf file"
        
        # Validate module syntax
        result = subprocess.run(
            ["tofu", "validate"] if self._tofu_available() else ["terraform", "validate"],
            capture_output=True, text=True, cwd=str(networking_module_dir)
        )
        assert result.returncode == 0, f"Networking module should be valid: {result.stderr}"
    
    def test_proxmox_vm_module_structure(self, opentofu_modules_dir):
        """Test Proxmox VM module follows proper structure"""
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        
        expected_files = [
            "main.tf",           # Main resource definitions
            "variables.tf",      # Input variables
            "outputs.tf",        # Output values
            "versions.tf",       # Provider version constraints
            "README.md"          # Module documentation
        ]
        
        for expected_file in expected_files:
            file_path = proxmox_module_dir / expected_file
            assert file_path.exists(), f"Proxmox VM module should have {expected_file}"
    
    def test_proxmox_vm_module_inputs_and_outputs(self, opentofu_modules_dir):
        """Test Proxmox VM module has required inputs and outputs"""
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        
        if not proxmox_module_dir.exists():
            pytest.skip("Proxmox VM module not implemented yet")
        
        # Check variables.tf for required inputs
        variables_file = proxmox_module_dir / "variables.tf"
        if variables_file.exists():
            variables_content = variables_file.read_text()
            
            required_variables = [
                "vm_name", "template_name", "target_node", "cores", "memory", 
                "disk_size", "network_bridge", "ssh_keys"
            ]
            
            for var_name in required_variables:
                assert f'variable "{var_name}"' in variables_content, \
                    f"Should define {var_name} variable"
        
        # Check outputs.tf for expected outputs
        outputs_file = proxmox_module_dir / "outputs.tf"
        if outputs_file.exists():
            outputs_content = outputs_file.read_text()
            
            expected_outputs = ["vm_id", "vm_ip", "vm_status"]
            
            for output_name in expected_outputs:
                assert f'output "{output_name}"' in outputs_content, \
                    f"Should define {output_name} output"
    
    def test_k3s_cluster_module_structure(self, opentofu_modules_dir):
        """Test K3s cluster module supports 3 masters + etcd configuration"""
        k3s_module_dir = opentofu_modules_dir / "modules" / "k3s-cluster"
        
        if not k3s_module_dir.exists():
            pytest.skip("K3s cluster module not implemented yet")
        
        # Check for main configuration
        main_file = k3s_module_dir / "main.tf"
        if main_file.exists():
            main_content = main_file.read_text()
            
            # Should support HA configuration
            ha_indicators = ["master_count", "etcd", "cluster-init", "server"]
            for indicator in ha_indicators:
                assert indicator in main_content, \
                    f"K3s module should support HA with {indicator}"
        
        # Check variables for cluster configuration
        variables_file = k3s_module_dir / "variables.tf"
        if variables_file.exists():
            variables_content = variables_file.read_text()
            
            cluster_variables = [
                "master_count", "worker_count", "k3s_version", 
                "cluster_token", "load_balancer_ip"
            ]
            
            for var_name in cluster_variables:
                assert f'variable "{var_name}"' in variables_content, \
                    f"Should define {var_name} variable for cluster config"
    
    def test_networking_module_haproxy_keepalived_support(self, opentofu_modules_dir):
        """Test networking module supports HAProxy + KeepAliveD configuration"""
        networking_module_dir = opentofu_modules_dir / "modules" / "networking"
        
        if not networking_module_dir.exists():
            pytest.skip("Networking module not implemented yet")
        
        main_file = networking_module_dir / "main.tf"
        if main_file.exists():
            main_content = main_file.read_text()
            
            # Should configure load balancing components
            lb_components = ["haproxy", "keepalived", "vrrp", "virtual_ip"]
            for component in lb_components:
                assert component.lower() in main_content.lower(), \
                    f"Networking module should configure {component}"
        
        # Check for load balancer variables
        variables_file = networking_module_dir / "variables.tf"
        if variables_file.exists():
            variables_content = variables_file.read_text()
            
            lb_variables = [
                "virtual_ip", "lb_nodes", "backend_servers", "health_check_port"
            ]
            
            for var_name in lb_variables:
                assert f'variable "{var_name}"' in variables_content, \
                    f"Should define {var_name} variable for load balancing"
    
    def test_environment_configurations_exist(self, opentofu_modules_dir):
        """Test environment-specific configurations exist"""
        environments_dir = opentofu_modules_dir / "environments"
        assert environments_dir.exists(), "Environments directory should exist"
        
        # Should have configurations for different environments
        expected_environments = ["dev", "staging", "prod"]
        
        for env in expected_environments:
            env_dir = environments_dir / env
            assert env_dir.exists(), f"Should have {env} environment configuration"
            
            # Each environment should have main configuration
            env_files = list(env_dir.glob("*.tf"))
            assert len(env_files) > 0, f"{env} environment should have .tf files"
    
    def test_state_backend_configuration(self, opentofu_modules_dir):
        """Test state backend is properly configured"""
        environments_dir = opentofu_modules_dir / "environments"
        
        if not environments_dir.exists():
            pytest.skip("Environment configurations not implemented yet")
        
        # Check prod environment for state backend config
        prod_dir = environments_dir / "prod"
        if prod_dir.exists():
            backend_files = list(prod_dir.glob("backend.tf")) + list(prod_dir.glob("*backend*"))
            
            if backend_files:
                backend_content = backend_files[0].read_text()
                
                # Should configure remote state backend
                backend_indicators = ["backend", "state", "remote"]
                assert any(indicator in backend_content.lower() for indicator in backend_indicators), \
                    "Should configure remote state backend"
    
    def test_provider_configuration(self, opentofu_modules_dir):
        """Test provider configuration for Proxmox"""
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        
        if not proxmox_module_dir.exists():
            pytest.skip("Proxmox module not implemented yet")
        
        # Check versions.tf for provider configuration
        versions_file = proxmox_module_dir / "versions.tf"
        if versions_file.exists():
            versions_content = versions_file.read_text()
            
            # Should configure Proxmox provider
            assert "proxmox" in versions_content.lower(), "Should configure Proxmox provider"
            assert "required_providers" in versions_content, "Should define required providers"
            assert "version" in versions_content, "Should specify provider version"
    
    def test_module_integration_plan(self, opentofu_modules_dir):
        """Test modules can be planned together (requires valid config)"""
        environments_dir = opentofu_modules_dir / "environments" / "dev"
        
        if not environments_dir.exists():
            pytest.skip("Development environment not implemented yet")
        
        # Initialize OpenTofu/Terraform
        init_result = subprocess.run(
            ["tofu", "init"] if self._tofu_available() else ["terraform", "init"],
            capture_output=True, text=True, cwd=str(environments_dir)
        )
        
        if init_result.returncode != 0:
            pytest.skip(f"Cannot initialize - provider not configured: {init_result.stderr}")
        
        # Test plan (dry run)
        plan_result = subprocess.run(
            ["tofu", "plan"] if self._tofu_available() else ["terraform", "plan"],
            capture_output=True, text=True, cwd=str(environments_dir)
        )
        
        # Plan should succeed even if provider is not configured
        # (it will fail on apply, but plan should validate syntax)
        assert "Error" not in plan_result.stderr or "authentication" in plan_result.stderr.lower(), \
            f"Plan should succeed or fail only on authentication: {plan_result.stderr}"
    
    def test_monitoring_stack_infrastructure_template(self, opentofu_modules_dir):
        """Test infrastructure template for monitoring stack exists"""
        environments_dir = opentofu_modules_dir / "environments"
        
        # Look for monitoring stack template
        monitoring_templates = []
        for env_dir in environments_dir.iterdir():
            if env_dir.is_dir():
                monitoring_files = list(env_dir.glob("*monitoring*")) + \
                                 list(env_dir.glob("*stack*"))
                monitoring_templates.extend(monitoring_files)
        
        if monitoring_templates:
            # Validate monitoring template structure
            for template in monitoring_templates:
                template_content = template.read_text()
                
                # Should reference our modules
                expected_modules = ["proxmox-vm", "k3s-cluster", "networking"]
                for module_name in expected_modules:
                    assert module_name in template_content, \
                        f"Monitoring template should use {module_name} module"
    
    def test_variable_validation_and_constraints(self, opentofu_modules_dir):
        """Test modules include proper variable validation"""
        k3s_module_dir = opentofu_modules_dir / "modules" / "k3s-cluster"
        
        if not k3s_module_dir.exists():
            pytest.skip("K3s cluster module not implemented yet")
        
        variables_file = k3s_module_dir / "variables.tf"
        if variables_file.exists():
            variables_content = variables_file.read_text()
            
            # Should validate master_count is odd
            if "master_count" in variables_content:
                # Look for validation block
                assert "validation" in variables_content, \
                    "Should validate master_count constraints"
    
    def test_resource_tagging_and_metadata(self, opentofu_modules_dir):
        """Test resources include proper tagging and metadata"""
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        
        if not proxmox_module_dir.exists():
            pytest.skip("Proxmox VM module not implemented yet")
        
        main_file = proxmox_module_dir / "main.tf"
        if main_file.exists():
            main_content = main_file.read_text()
            
            # Should include resource tags/metadata
            metadata_fields = ["tags", "description", "created_by"]
            for field in metadata_fields:
                assert field in main_content.lower(), \
                    f"Resources should include {field} metadata"
    
    def test_data_sources_and_lookups(self, opentofu_modules_dir):
        """Test modules use data sources for dynamic lookups"""
        proxmox_module_dir = opentofu_modules_dir / "modules" / "proxmox-vm"
        
        if not proxmox_module_dir.exists():
            pytest.skip("Proxmox VM module not implemented yet")
        
        tf_files = list(proxmox_module_dir.glob("*.tf"))
        
        for tf_file in tf_files:
            tf_content = tf_file.read_text()
            
            # Should use data sources for lookups
            if "data" in tf_content:
                # Common data sources for infrastructure
                data_sources = ["template", "network", "node"]
                # At least one data source should be present
                assert any(ds in tf_content.lower() for ds in data_sources), \
                    "Should use data sources for dynamic lookups"
    
    def test_module_outputs_for_integration(self, opentofu_modules_dir):
        """Test modules provide outputs needed for integration"""
        modules = ["proxmox-vm", "k3s-cluster", "networking"]
        
        for module_name in modules:
            module_dir = opentofu_modules_dir / "modules" / module_name
            
            if not module_dir.exists():
                continue
            
            outputs_file = module_dir / "outputs.tf"
            if outputs_file.exists():
                outputs_content = outputs_file.read_text()
                
                # Each module should provide integration outputs
                assert "output" in outputs_content, f"{module_name} should define outputs"
                
                # Specific outputs for integration
                if module_name == "k3s-cluster":
                    integration_outputs = ["kubeconfig", "cluster_endpoint", "cluster_token"]
                    for output in integration_outputs:
                        assert output in outputs_content, \
                            f"K3s module should output {output}"
    
    def test_security_group_and_firewall_rules(self, opentofu_modules_dir):
        """Test modules include proper security configuration"""
        networking_module_dir = opentofu_modules_dir / "modules" / "networking"
        
        if not networking_module_dir.exists():
            pytest.skip("Networking module not implemented yet")
        
        tf_files = list(networking_module_dir.glob("*.tf"))
        
        for tf_file in tf_files:
            tf_content = tf_file.read_text()
            
            # Should configure security rules
            security_keywords = ["firewall", "security", "port", "protocol"]
            if any(keyword in tf_content.lower() for keyword in security_keywords):
                # Should allow required K3s ports
                k3s_ports = ["6443", "10250", "2379", "2380"]
                # Note: Not all ports may be in the same file
                # This test verifies security configuration exists
                assert any(port in tf_content for port in k3s_ports), \
                    "Should configure K3s required ports"
    
    def _tofu_available(self):
        """Check if OpenTofu command is available"""
        try:
            subprocess.run(["tofu", "version"], capture_output=True)
            return True
        except FileNotFoundError:
            return False