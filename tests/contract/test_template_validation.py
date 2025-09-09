"""
Contract tests for Template Validation API
Tests must FAIL initially - no implementation exists yet
"""
import pytest
import httpx
from typing import Dict, Any


class TestTemplateValidationAPI:
    """Contract tests for template parameter validation"""
    
    BASE_URL = "http://localhost:8080/api/v1"
    
    @pytest.fixture
    async def client(self):
        """HTTP client for API testing"""
        async with httpx.AsyncClient(base_url=self.BASE_URL) as client:
            yield client
    
    async def test_validate_monitoring_stack_minimal_config(self, client):
        """Test validation of minimal monitoring stack configuration"""
        minimal_config = {
            "configuration": {
                "base_os": "rockylinux-9",
                "hardening_profile": "cis-level1",
                "domain": "monitoring.homelab.local",
                "network_subnet": "192.168.100.0/24",
                "k3s_masters": 3
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0",
            json=minimal_config
        )
        
        # This MUST fail - no implementation exists yet
        assert response.status_code == 200, "Should validate minimal configuration"
        
        data = response.json()
        assert data["valid"] is True, "Minimal config should be valid"
        assert "warnings" in data, "Should return warnings if any"
    
    async def test_validate_os_support_constraints(self, client):
        """Test OS support validation constraints"""
        test_cases = [
            ("rockylinux-9", True),
            ("ubuntu-server-24.04", True),
            ("debian-12", True),
            ("centos-7", False),  # Unsupported
            ("windows-2022", False),  # Unsupported
            ("invalid-os", False)  # Invalid
        ]
        
        for os_name, should_be_valid in test_cases:
            config = {
                "configuration": {
                    "base_os": os_name,
                    "hardening_profile": "cis-level1",
                    "domain": "test.homelab.local",
                    "k3s_masters": 3
                }
            }
            
            response = await client.post(
                "/templates/monitoring-stack-v1.2.0",
                json=config
            )
            
            data = response.json()
            if should_be_valid:
                assert data["valid"] is True, f"OS {os_name} should be valid"
            else:
                assert data["valid"] is False, f"OS {os_name} should be invalid"
                assert any("base_os" in error["parameter"] for error in data.get("errors", [])), \
                    f"Should have base_os validation error for {os_name}"
    
    async def test_validate_hardening_profile_constraints(self, client):
        """Test hardening profile validation"""
        test_cases = [
            ("cis-level1", True),
            ("custom", True),
            ("cis-level2", False),  # Not supported
            ("stig", False),  # Not supported
            ("invalid-profile", False)
        ]
        
        for profile, should_be_valid in test_cases:
            config = {
                "configuration": {
                    "base_os": "rockylinux-9",
                    "hardening_profile": profile,
                    "domain": "test.homelab.local",
                    "k3s_masters": 3
                }
            }
            
            response = await client.post(
                "/templates/monitoring-stack-v1.2.0",
                json=config
            )
            
            data = response.json()
            if should_be_valid:
                assert data["valid"] is True, f"Profile {profile} should be valid"
            else:
                assert data["valid"] is False, f"Profile {profile} should be invalid"
    
    async def test_validate_k3s_master_count_constraint(self, client):
        """Test K3s master count validation (must be odd)"""
        test_cases = [
            (1, True),   # Odd, minimum
            (3, True),   # Odd, recommended
            (5, True),   # Odd, high availability
            (2, False),  # Even - invalid
            (4, False),  # Even - invalid
            (0, False),  # Zero - invalid
            (-1, False)  # Negative - invalid
        ]
        
        for master_count, should_be_valid in test_cases:
            config = {
                "configuration": {
                    "base_os": "rockylinux-9",
                    "hardening_profile": "cis-level1",
                    "domain": "test.homelab.local",
                    "k3s_masters": master_count
                }
            }
            
            response = await client.post(
                "/templates/monitoring-stack-v1.2.0",
                json=config
            )
            
            data = response.json()
            if should_be_valid:
                assert data["valid"] is True, f"Master count {master_count} should be valid"
            else:
                assert data["valid"] is False, f"Master count {master_count} should be invalid"
                assert any("k3s_masters" in error["parameter"] for error in data.get("errors", [])), \
                    "Should have k3s_masters validation error"
    
    async def test_validate_network_configuration(self, client):
        """Test network configuration validation"""
        test_cases = [
            ("192.168.1.0/24", "192.168.1.10", True),
            ("10.0.0.0/16", "10.0.0.10", True),
            ("172.16.0.0/12", "172.16.0.10", True),
            ("invalid-subnet", "192.168.1.10", False),
            ("192.168.1.0/24", "invalid-vip", False),
            ("192.168.1.0/24", "10.0.0.10", False),  # VIP not in subnet
        ]
        
        for subnet, vip, should_be_valid in test_cases:
            config = {
                "configuration": {
                    "base_os": "rockylinux-9",
                    "hardening_profile": "cis-level1",
                    "domain": "test.homelab.local",
                    "network_subnet": subnet,
                    "load_balancer_vip": vip,
                    "k3s_masters": 3
                }
            }
            
            response = await client.post(
                "/templates/monitoring-stack-v1.2.0",
                json=config
            )
            
            data = response.json()
            if should_be_valid:
                assert data["valid"] is True, f"Network config {subnet}/{vip} should be valid"
            else:
                assert data["valid"] is False, f"Network config {subnet}/{vip} should be invalid"
    
    async def test_validate_domain_configuration(self, client):
        """Test domain name validation"""
        test_cases = [
            ("monitoring.homelab.local", True),
            ("test.example.com", True),
            ("single-word", False),
            ("", False),  # Empty domain
            ("invalid..domain", False),
            ("domain-with-invalid-characters!", False)
        ]
        
        for domain, should_be_valid in test_cases:
            config = {
                "configuration": {
                    "base_os": "rockylinux-9",
                    "hardening_profile": "cis-level1",
                    "domain": domain,
                    "k3s_masters": 3
                }
            }
            
            response = await client.post(
                "/templates/monitoring-stack-v1.2.0",
                json=config
            )
            
            data = response.json()
            if should_be_valid:
                assert data["valid"] is True, f"Domain {domain} should be valid"
            else:
                assert data["valid"] is False, f"Domain {domain} should be invalid"
    
    async def test_validate_resource_constraints(self, client):
        """Test resource requirement validation"""
        config = {
            "configuration": {
                "base_os": "rockylinux-9",
                "hardening_profile": "cis-level1",
                "domain": "test.homelab.local",
                "k3s_masters": 3,
                "master_memory": "2048",  # Below recommended
                "worker_memory": "4096"
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0",
            json=config
        )
        
        data = response.json()
        # Should be valid but with warnings about low resources
        assert data["valid"] is True, "Should accept low resource configuration"
        assert "warnings" in data, "Should warn about resource constraints"
        assert len(data["warnings"]) > 0, "Should have resource warnings"
    
    async def test_validate_missing_required_parameters(self, client):
        """Test validation fails for missing required parameters"""
        incomplete_config = {
            "configuration": {
                "base_os": "rockylinux-9"
                # Missing required parameters
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0",
            json=incomplete_config
        )
        
        assert response.status_code == 400, "Should return validation error"
        
        data = response.json()
        assert data["valid"] is False, "Should be invalid"
        assert "errors" in data, "Should return error list"
        
        # Check for specific missing parameters
        error_params = [error["parameter"] for error in data["errors"]]
        assert "domain" in error_params, "Should require domain parameter"
        assert "k3s_masters" in error_params, "Should require k3s_masters parameter"
    
    async def test_validate_parameter_types(self, client):
        """Test parameter type validation"""
        type_test_config = {
            "configuration": {
                "base_os": "rockylinux-9",
                "hardening_profile": "cis-level1",
                "domain": "test.homelab.local",
                "k3s_masters": "three",  # Should be integer
                "master_memory": 4096,   # Should be string
                "enable_tls": "yes"      # Should be boolean
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0",
            json=type_test_config
        )
        
        data = response.json()
        assert data["valid"] is False, "Should be invalid due to type mismatches"
        
        # Check for type validation errors
        error_messages = [error["message"] for error in data.get("errors", [])]
        assert any("type" in msg.lower() for msg in error_messages), \
            "Should have type validation errors"
    
    async def test_validate_template_not_found(self, client):
        """Test validation of non-existent template"""
        config = {
            "configuration": {
                "base_os": "rockylinux-9"
            }
        }
        
        response = await client.post(
            "/templates/nonexistent-template",
            json=config
        )
        
        assert response.status_code == 404, "Should return 404 for non-existent template"