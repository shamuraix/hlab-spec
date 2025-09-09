"""
Contract tests for Template Catalog API
Tests must FAIL initially - no implementation exists yet
"""
import pytest
import httpx
from typing import Dict, Any


class TestTemplateCatalogAPI:
    """Contract tests for template catalog API endpoints"""
    
    BASE_URL = "http://localhost:8080/api/v1"
    
    @pytest.fixture
    async def client(self):
        """HTTP client for API testing"""
        async with httpx.AsyncClient(base_url=self.BASE_URL) as client:
            yield client
    
    async def test_get_templates_endpoint_exists(self, client):
        """Test that GET /templates endpoint exists and responds"""
        response = await client.get("/templates")
        # This MUST fail - no implementation exists yet
        assert response.status_code != 404, "Template catalog API endpoint should exist"
        assert response.status_code == 200, "Should return successful response"
    
    async def test_get_templates_response_schema(self, client):
        """Test GET /templates response matches OpenAPI schema"""
        response = await client.get("/templates")
        assert response.status_code == 200
        
        data = response.json()
        # Validate response structure from contract spec
        assert "templates" in data, "Response should contain templates array"
        assert "total" in data, "Response should contain total count"
        assert "limit" in data, "Response should contain limit"
        assert "offset" in data, "Response should contain offset"
        
        assert isinstance(data["templates"], list), "Templates should be array"
        assert isinstance(data["total"], int), "Total should be integer"
        assert isinstance(data["limit"], int), "Limit should be integer" 
        assert isinstance(data["offset"], int), "Offset should be integer"
    
    async def test_get_templates_with_category_filter(self, client):
        """Test GET /templates with category filter"""
        response = await client.get("/templates?category=monitoring")
        assert response.status_code == 200
        
        data = response.json()
        # Validate filtering works
        for template in data["templates"]:
            assert template["category"] == "monitoring", "Should only return monitoring templates"
    
    async def test_get_templates_with_platform_filter(self, client):
        """Test GET /templates with platform filter"""
        response = await client.get("/templates?platform=k3s")
        assert response.status_code == 200
        
        data = response.json()
        # Validate platform filtering
        for template in data["templates"]:
            assert "k3s" in template["platform_support"], "Should support k3s platform"
    
    async def test_get_templates_with_search(self, client):
        """Test GET /templates with search parameter"""
        response = await client.get("/templates?search=monitoring")
        assert response.status_code == 200
        
        data = response.json()
        # Validate search functionality
        for template in data["templates"]:
            template_text = f"{template['name']} {template['description']}".lower()
            assert "monitoring" in template_text, "Search should match name or description"
    
    async def test_get_templates_pagination(self, client):
        """Test GET /templates pagination parameters"""
        response = await client.get("/templates?limit=5&offset=0")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["templates"]) <= 5, "Should respect limit parameter"
        assert data["limit"] == 5, "Should return requested limit"
        assert data["offset"] == 0, "Should return requested offset"
    
    async def test_get_single_template_endpoint(self, client):
        """Test GET /templates/{templateId} endpoint"""
        # This should fail - no templates exist yet
        response = await client.get("/templates/monitoring-stack-v1.2.0")
        assert response.status_code == 200, "Should return template details"
        
        data = response.json()
        # Validate detailed template schema
        required_fields = ["id", "name", "version", "description", "category", 
                          "platform_support", "os_support", "parameters", "dependencies"]
        for field in required_fields:
            assert field in data, f"Template should contain {field} field"
    
    async def test_get_nonexistent_template(self, client):
        """Test GET /templates/{templateId} with non-existent ID"""
        response = await client.get("/templates/nonexistent-template")
        assert response.status_code == 404, "Should return 404 for non-existent template"
        
        data = response.json()
        assert "detail" in data or "message" in data, "Should include error message"
    
    async def test_template_validation_endpoint(self, client):
        """Test POST /templates/{templateId}/validate endpoint"""
        template_config = {
            "configuration": {
                "base_os": "rockylinux-9",
                "hardening_profile": "cis-level1",
                "domain": "test.homelab.local",
                "k3s_masters": 3
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0", 
            json=template_config
        )
        
        # Should validate configuration successfully
        assert response.status_code == 200, "Should validate configuration"
        
        data = response.json()
        assert "valid" in data, "Response should indicate if valid"
        assert data["valid"] is True, "Valid configuration should pass validation"
    
    async def test_template_validation_with_invalid_config(self, client):
        """Test template validation with invalid configuration"""
        invalid_config = {
            "configuration": {
                "base_os": "invalid-os",
                "k3s_masters": 2,  # Should be odd number
                "domain": ""  # Should be required
            }
        }
        
        response = await client.post(
            "/templates/monitoring-stack-v1.2.0",
            json=invalid_config
        )
        
        assert response.status_code == 400, "Should return validation error"
        
        data = response.json()
        assert "valid" in data, "Response should indicate validation result"
        assert data["valid"] is False, "Invalid configuration should fail"
        assert "errors" in data, "Should return validation errors"
        assert len(data["errors"]) > 0, "Should specify validation errors"
    
    async def test_template_schema_compliance(self, client):
        """Test that template responses comply with OpenAPI schema"""
        response = await client.get("/templates")
        assert response.status_code == 200
        
        data = response.json()
        if data["templates"]:
            template = data["templates"][0]
            
            # Validate template summary schema
            required_summary_fields = ["id", "name", "version", "description", 
                                     "category", "platform_support", "created_at"]
            for field in required_summary_fields:
                assert field in template, f"Template summary should contain {field}"
            
            # Validate data types
            assert isinstance(template["platform_support"], list), "platform_support should be array"
            assert isinstance(template["version"], str), "version should be string"
            
            # Test detailed template endpoint
            response = await client.get(f"/templates/{template['id']}")
            assert response.status_code == 200
            
            detailed = response.json()
            detailed_fields = ["parameters", "dependencies", "outputs", "metadata"]
            for field in detailed_fields:
                assert field in detailed, f"Detailed template should contain {field}"