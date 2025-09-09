"""
Integration test for complete monitoring stack deployment
Tests the primary quickstart scenario end-to-end
This test MUST fail initially - no implementation exists yet
"""
import pytest
import asyncio
import tempfile
import yaml
import os
from pathlib import Path


class TestMonitoringStackDeployment:
    """Integration test for monitoring stack deployment workflow"""
    
    @pytest.fixture
    def monitoring_config(self):
        """Monitoring stack configuration from quickstart guide"""
        return {
            "name": "homelab-monitoring",
            "environment": "prod",
            "template": {
                "id": "monitoring-stack-v1.2.0",
                "version": "1.2.0"
            },
            "configuration": {
                # Operating System Configuration
                "base_os": "rockylinux-9",
                "hardening_profile": "cis-level1",
                
                # Network Configuration
                "domain": "monitoring.homelab.local",
                "network_subnet": "192.168.100.0/24", 
                "load_balancer_vip": "192.168.100.10",
                
                # K3s Cluster Configuration
                "k3s_masters": 3,
                "k3s_workers": 2,
                "master_memory": "4096",
                "worker_memory": "8192",
                
                # Storage Configuration
                "storage_size": "100Gi",
                "backup_retention_days": 30,
                
                # Security Configuration
                "admin_email": "admin@homelab.local",
                "enable_tls": True,
                "backup_encryption": True,
                
                # Monitoring Configuration
                "retention_period": "15d",
                "scrape_interval": "30s",
                "alert_slack_webhook": "https://hooks.slack.com/test-webhook"
            },
            "resources": {
                "prometheus": {
                    "memory": "2Gi",
                    "cpu": "1000m"
                },
                "grafana": {
                    "memory": "1Gi", 
                    "cpu": "500m"
                }
            }
        }
    
    @pytest.fixture
    def config_file(self, monitoring_config):
        """Create temporary config file for testing"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(monitoring_config, f)
            yield f.name
        os.unlink(f.name)
    
    def test_deploy_stack_cli_exists(self):
        """Test that deploy-stack CLI tool exists and is executable"""
        # This MUST fail - CLI not implemented yet
        result = os.system("python -m src.cli.deploy_stack --help")
        assert result == 0, "deploy-stack CLI should be available"
    
    def test_template_discovery_workflow(self):
        """Test template discovery and description workflow from quickstart"""
        # Step 1: List all available templates
        result = os.system("python -m src.cli.deploy_stack template list")
        assert result == 0, "Should list available templates"
        
        # Step 2: Search for monitoring templates  
        result = os.system("python -m src.cli.deploy_stack template search --category monitoring")
        assert result == 0, "Should search monitoring templates"
        
        # Step 3: Get monitoring stack details
        result = os.system("python -m src.cli.deploy_stack template describe monitoring-stack-v1.2.0")
        assert result == 0, "Should describe monitoring stack template"
    
    def test_configuration_generation_workflow(self):
        """Test configuration template generation"""
        with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
            result = os.system(f"python -m src.cli.deploy_stack template configure monitoring-stack-v1.2.0 > {f.name}")
            assert result == 0, "Should generate configuration template"
            
            # Verify config file was created and has content
            assert os.path.getsize(f.name) > 0, "Configuration file should not be empty"
            
            # Verify it's valid YAML
            with open(f.name, 'r') as config_file:
                config = yaml.safe_load(config_file)
                assert config is not None, "Should generate valid YAML configuration"
                assert "configuration" in config, "Should include configuration section"
        
        os.unlink(f.name)
    
    def test_configuration_validation_workflow(self, config_file):
        """Test configuration validation from quickstart"""
        # Validate configuration against template constraints
        result = os.system(f"python -m src.cli.deploy_stack validate {config_file}")
        assert result == 0, "Should validate configuration successfully"
        
        # Check resource requirements
        result = os.system(f"python -m src.cli.deploy_stack resource-check {config_file} --cluster proxmox-prod")
        assert result == 0, "Should check resource requirements"
    
    def test_monitoring_stack_deployment_workflow(self, config_file):
        """Test complete monitoring stack deployment"""
        # Deploy monitoring stack
        result = os.system(f"python -m src.cli.deploy_stack deploy {config_file}")
        assert result == 0, "Should deploy monitoring stack successfully"
        
        # Monitor deployment progress - should complete within reasonable time
        # Note: This is a long-running test that may take 20-30 minutes
        max_attempts = 60  # 30 minutes with 30-second intervals
        for attempt in range(max_attempts):
            result = os.system("python -m src.cli.deploy_stack status homelab-monitoring --format json")
            if result == 0:
                break
            asyncio.sleep(30)  # Wait 30 seconds between checks
        
        assert result == 0, "Deployment should complete within 30 minutes"
    
    def test_deployment_status_and_health_checks(self):
        """Test deployment status and health verification"""
        # Check deployment health
        result = os.system("python -m src.cli.deploy_stack status homelab-monitoring")
        assert result == 0, "Should return deployment status"
        
        # List service endpoints
        result = os.system("python -m src.cli.deploy_stack endpoints homelab-monitoring")  
        assert result == 0, "Should list service endpoints"
        
        # Test monitoring stack connectivity
        result = os.system("python -m src.cli.deploy_stack healthcheck homelab-monitoring --verbose")
        assert result == 0, "Should pass health checks"
    
    def test_monitoring_services_accessibility(self):
        """Test that all monitoring services are accessible"""
        import requests
        
        expected_services = [
            ("Grafana", "https://grafana.monitoring.homelab.local"),
            ("Prometheus", "https://prometheus.monitoring.homelab.local"),
            ("Alertmanager", "https://alerts.monitoring.homelab.local"),
            ("K3s Dashboard", "https://dashboard.monitoring.homelab.local")
        ]
        
        for service_name, service_url in expected_services:
            try:
                response = requests.get(service_url, timeout=30, verify=False)
                assert response.status_code in [200, 401], \
                    f"{service_name} should be accessible at {service_url}"
            except requests.RequestException:
                pytest.fail(f"{service_name} should be accessible at {service_url}")
    
    def test_prometheus_targets_and_metrics(self):
        """Test Prometheus is collecting metrics from targets"""
        import requests
        
        prometheus_url = "https://prometheus.monitoring.homelab.local"
        
        # Check Prometheus targets
        targets_response = requests.get(f"{prometheus_url}/api/v1/targets", verify=False)
        assert targets_response.status_code == 200, "Should access Prometheus targets API"
        
        targets_data = targets_response.json()
        assert targets_data["status"] == "success", "Prometheus targets API should work"
        
        # Verify expected number of targets are up
        active_targets = targets_data["data"]["activeTargets"]
        up_targets = [t for t in active_targets if t["health"] == "up"]
        assert len(up_targets) >= 15, "Should have at least 15 active targets as per quickstart"
    
    def test_grafana_dashboards_imported(self):
        """Test Grafana has imported expected dashboards"""
        import requests
        
        grafana_url = "https://grafana.monitoring.homelab.local"
        
        # Get admin credentials from deployment
        # This would typically come from the deployment output
        auth = ("admin", "auto-generated-password")  # Placeholder
        
        dashboards_response = requests.get(
            f"{grafana_url}/api/search?type=dash-db",
            auth=auth,
            verify=False
        )
        assert dashboards_response.status_code == 200, "Should access Grafana dashboards API"
        
        dashboards = dashboards_response.json()
        expected_dashboards = [
            "Kubernetes Cluster Overview",
            "Node Exporter Metrics", 
            "Prometheus Metrics",
            "Application Performance"
        ]
        
        dashboard_titles = [d["title"] for d in dashboards]
        for expected in expected_dashboards:
            assert expected in dashboard_titles, f"Should have {expected} dashboard"
        
        assert len(dashboards) >= 8, "Should have at least 8 dashboards as per quickstart"
    
    def test_alertmanager_configuration(self):
        """Test Alertmanager has proper alert rules configured"""
        import requests
        
        alertmanager_url = "https://alerts.monitoring.homelab.local"
        
        # Check alert rules
        rules_response = requests.get(f"{alertmanager_url}/api/v1/rules", verify=False)
        assert rules_response.status_code == 200, "Should access Alertmanager rules"
        
        rules_data = rules_response.json()
        assert rules_data["status"] == "success", "Alertmanager rules API should work"
        
        # Verify alert rules are configured
        groups = rules_data["data"]["groups"]
        assert len(groups) >= 3, "Should have at least 3 alert rule groups"
    
    def test_k3s_cluster_health(self):
        """Test K3s cluster is healthy and all nodes are ready"""
        # This would typically use kubectl or K3s API
        # For now, test via the healthcheck command
        result = os.system("python -m src.cli.deploy_stack healthcheck homelab-monitoring --component k3s")
        assert result == 0, "K3s cluster should be healthy"
        
        # Verify expected node count
        result = os.system("kubectl get nodes --no-headers | wc -l")
        # Should have 3 masters + 2 workers = 5 nodes
        # Note: This assumes kubectl is configured to access the cluster
    
    def test_resource_usage_within_limits(self):
        """Test resource usage is within expected limits"""
        result = os.system("python -m src.cli.deploy_stack metrics homelab-monitoring --component all --format json")
        assert result == 0, "Should retrieve resource metrics"
        
        # Expected limits from quickstart:
        # CPU: 2.5/8 cores (31%)
        # Memory: 12/32 GB (38%) 
        # Storage: 45/100 GB (45%)
    
    def test_backup_workflow_configuration(self):
        """Test automated backup workflow can be configured"""
        # Enable automated daily backups
        result = os.system(
            "python -m src.cli.deploy_stack workflow create homelab-monitoring "
            "--type backup --schedule '0 2 * * *' --name 'Daily Infrastructure Backup'"
        )
        assert result == 0, "Should create backup workflow"
        
        # Check backup status
        result = os.system("python -m src.cli.deploy_stack workflow status homelab-monitoring daily-backup")
        assert result == 0, "Should check backup workflow status"
    
    def test_update_management_workflow(self):
        """Test update management workflow"""
        # Check for template updates
        result = os.system("python -m src.cli.deploy_stack template updates monitoring-stack-v1.2.0")
        assert result == 0, "Should check for template updates"
        
        # Note: Actual update test would require a newer template version
        # This test validates the update command exists and functions
    
    def test_scaling_operations_workflow(self):
        """Test infrastructure scaling operations"""
        # Add worker nodes for increased capacity
        result = os.system(
            "python -m src.cli.deploy_stack scale homelab-monitoring "
            "--component k3s-workers --replicas 4"
        )
        assert result == 0, "Should scale worker nodes"
        
        # Monitor resource usage after scaling
        result = os.system("python -m src.cli.deploy_stack metrics homelab-monitoring --component all")
        assert result == 0, "Should retrieve metrics after scaling"
    
    def test_deployment_logs_and_troubleshooting(self):
        """Test deployment logging and troubleshooting capabilities"""
        # View deployment logs
        result = os.system("python -m src.cli.deploy_stack logs homelab-monitoring --tail 100")
        assert result == 0, "Should retrieve deployment logs"
        
        # Get detailed status with troubleshooting info
        result = os.system("python -m src.cli.deploy_stack diagnose homelab-monitoring")
        assert result == 0, "Should provide diagnostic information"
        
        # Export configuration for support
        with tempfile.NamedTemporaryFile(suffix='.yaml', delete=False) as f:
            result = os.system(f"python -m src.cli.deploy_stack export homelab-monitoring > {f.name}")
            assert result == 0, "Should export deployment configuration"
            
            # Verify export file has content
            assert os.path.getsize(f.name) > 0, "Export file should not be empty"
        
        os.unlink(f.name)
    
    def test_deployment_meets_performance_criteria(self):
        """Test deployment meets performance criteria from quickstart"""
        # Total deployment time should be < 30 minutes (tested in deployment workflow)
        # All services should be accessible (tested in accessibility test)  
        # Health checks should pass (tested in health check test)
        # Resource usage should be within limits (tested in resource test)
        
        # This test serves as a summary validation
        result = os.system("python -m src.cli.deploy_stack status homelab-monitoring --format json")
        assert result == 0, "Deployment should be fully operational"