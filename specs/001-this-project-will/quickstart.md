# Quickstart Guide: Homelab Infrastructure as Code Platform

**Status**: Design Complete  
**Date**: 2025-09-09  
**Audience**: Homelab enthusiasts ready to deploy automated infrastructure

## Overview
This quickstart guide demonstrates the primary user journey: deploying a complete monitoring stack using the homelab IaC platform with minimal configuration input.

---

## Prerequisites

### Infrastructure Requirements
- Proxmox 8+ cluster with at least 3 nodes
- 32GB RAM minimum per Proxmox node
- 500GB storage available for VMs and containers
- Network access between all nodes
- Internet connectivity for package downloads

### Access Requirements  
- Proxmox cluster administrator credentials
- SSH key pair for VM access
- Domain name or IP ranges for service access

---

## Quick Start: Deploy Monitoring Stack

### Step 1: Discover Available Templates
```bash
# List all available templates
deploy-stack template list

# Search for monitoring templates
deploy-stack template search --category monitoring

# Get monitoring stack details
deploy-stack template describe monitoring-stack-v1.2.0
```

**Expected Output**: Template catalog showing monitoring stack with Prometheus, Grafana, Alertmanager, and Loki components.

### Step 2: Configure Deployment Parameters
```bash
# Generate configuration template
deploy-stack template configure monitoring-stack-v1.2.0 > monitoring-config.yaml

# Edit configuration file
vim monitoring-config.yaml
```

**Sample Configuration** (monitoring-config.yaml):
```yaml
# Deployment Configuration for Monitoring Stack
name: "homelab-monitoring"
environment: "prod"
template:
  id: "monitoring-stack-v1.2.0"
  version: "1.2.0"

# Required Parameters
configuration:
  # Operating System Configuration
  base_os: "rockylinux-9"              # Primary OS template
  hardening_profile: "cis-level1"      # CIS Level 1 security baseline
  
  # Network Configuration
  domain: "monitoring.homelab.local"
  network_subnet: "192.168.100.0/24"
  load_balancer_vip: "192.168.100.10"
  
  # K3s Cluster Configuration
  k3s_masters: 3
  k3s_workers: 2
  master_memory: "4096"
  worker_memory: "8192"
  
  # Storage Configuration
  storage_size: "100Gi"
  backup_retention_days: 30
  
  # Security Configuration
  admin_email: "admin@homelab.local"
  enable_tls: true
  backup_encryption: true
  
  # Monitoring Configuration
  retention_period: "15d"
  scrape_interval: "30s"
  alert_slack_webhook: "https://hooks.slack.com/your-webhook"

# Optional: Resource Overrides
resources:
  prometheus:
    memory: "2Gi"
    cpu: "1000m"
  grafana:
    memory: "1Gi"
    cpu: "500m"
```

### Step 3: Validate Configuration
```bash
# Validate configuration against template constraints
deploy-stack validate monitoring-config.yaml

# Check resource requirements
deploy-stack resource-check monitoring-config.yaml --cluster proxmox-prod
```

**Expected Output**: 
- ✅ Configuration validation passed
- ✅ Resource requirements met
- ✅ Network configuration valid
- ⚠️  Warnings (if any): Recommended resource adjustments

### Step 4: Deploy Infrastructure
```bash
# Deploy monitoring stack
deploy-stack deploy monitoring-config.yaml

# Monitor deployment progress
deploy-stack status homelab-monitoring --follow
```

**Expected Output**: 
```
Deployment: homelab-monitoring (monitoring-stack-v1.2.0)
Status: deploying
Progress: [████████░░] 80%

✅ Packer images created (2/2)
✅ HAProxy/KeepAliveD VMs deployed (2/2) 
✅ K3s master nodes provisioned (3/3)
✅ K3s worker nodes provisioned (2/2)
✅ Monitoring namespace created
🔄 Deploying Prometheus stack...
🔄 Configuring Grafana dashboards...
⏳ Waiting for all pods to be ready...
```

### Step 5: Verify Deployment
```bash
# Check deployment health
deploy-stack status homelab-monitoring

# List service endpoints
deploy-stack endpoints homelab-monitoring

# Test monitoring stack connectivity
deploy-stack healthcheck homelab-monitoring --verbose
```

**Expected Output**:
```
Deployment: homelab-monitoring
Status: deployed ✅
Health: healthy ✅
Uptime: 5 minutes

Service Endpoints:
- Grafana: https://grafana.monitoring.homelab.local (admin/auto-generated)
- Prometheus: https://prometheus.monitoring.homelab.local  
- Alertmanager: https://alerts.monitoring.homelab.local
- K3s Dashboard: https://dashboard.monitoring.homelab.local

Resource Usage:
- CPU: 2.5/8 cores (31%)
- Memory: 12/32 GB (38%)
- Storage: 45/100 GB (45%)

Health Checks: All Passing ✅
- Prometheus: Targets 15/15 up
- Grafana: 8 dashboards imported
- Alertmanager: 3 alert rules configured
- K3s: 5/5 nodes ready
```

### Step 6: Access and Configure Services

**Access Grafana Dashboard**:
1. Navigate to `https://grafana.monitoring.homelab.local`
2. Login with admin credentials (displayed in deployment output)
3. Explore pre-configured dashboards:
   - Kubernetes Cluster Overview
   - Node Exporter Metrics
   - Prometheus Metrics
   - Application Performance

**Set Up Alerting**:
1. Alerts are pre-configured for common scenarios
2. Slack notifications configured per deployment settings
3. Custom alert rules can be added via Grafana UI

---

## Day-2 Operations Examples

### Automated Backup Workflow
```bash
# Enable automated daily backups
deploy-stack workflow create homelab-monitoring \
  --type backup \
  --schedule "0 2 * * *" \
  --name "Daily Infrastructure Backup"

# Check backup status
deploy-stack workflow status homelab-monitoring daily-backup
```

### Update Management
```bash
# Check for template updates
deploy-stack template updates monitoring-stack-v1.2.0

# Update to latest version with automatic rollback on failure
deploy-stack update homelab-monitoring \
  --template-version 1.3.0 \
  --rollback-on-failure

# Monitor update progress
deploy-stack status homelab-monitoring --follow
```

### Scaling Operations
```bash
# Add worker nodes for increased capacity
deploy-stack scale homelab-monitoring \
  --component k3s-workers \
  --replicas 4

# Monitor resource usage after scaling
deploy-stack metrics homelab-monitoring --component all
```

---

## Validation Scenarios

### Scenario 1: Complete Stack Deployment ✅
- **Given**: Fresh Proxmox cluster with sufficient resources
- **When**: Monitoring stack deployed with standard configuration
- **Then**: All services accessible, dashboards populated, alerts configured

### Scenario 2: Configuration Customization ✅
- **Given**: Standard monitoring template
- **When**: Custom resource limits and retention policies applied
- **Then**: Deployment reflects customizations while maintaining security defaults

### Scenario 3: Failed Deployment Recovery ✅
- **Given**: Deployment fails due to resource constraints
- **When**: Resource limits adjusted and deployment retried
- **Then**: Deployment succeeds with updated configuration

### Scenario 4: Day-2 Operations ✅
- **Given**: Successfully deployed monitoring stack
- **When**: Automated backup and update workflows configured
- **Then**: Infrastructure self-maintains with minimal intervention

---

## Troubleshooting

### Common Issues

**Problem**: Template validation fails with parameter constraints
```bash
Error: Parameter 'k3s_masters' must be odd number (1, 3, 5, 7)
```
**Solution**: Adjust k3s_masters to odd number in configuration file

**Problem**: Insufficient resources for deployment
```bash
Error: Insufficient memory: need 24GB, available 16GB
```
**Solution**: Reduce resource requests or add cluster capacity

**Problem**: Network connectivity issues
```bash
Error: Cannot reach load balancer VIP 192.168.100.10
```
**Solution**: Verify network configuration and VRRP settings

### Getting Help
```bash
# View deployment logs
deploy-stack logs homelab-monitoring --tail 100

# Get detailed status with troubleshooting info
deploy-stack diagnose homelab-monitoring

# Export configuration for support
deploy-stack export homelab-monitoring > deployment-debug.yaml
```

---

## Next Steps

After successful monitoring stack deployment:

1. **Deploy Additional Stacks**: Explore CI/CD, storage, or security templates
2. **Customize Templates**: Create organization-specific template variations  
3. **Integrate Services**: Connect monitoring to existing infrastructure
4. **Automate Operations**: Set up comprehensive day-2 workflows
5. **Scale Infrastructure**: Add compute capacity as workloads grow

**Additional Templates to Consider**:
- `ci-cd-stack-v1.0.0`: GitOps pipeline with AWX and Gitea
- `storage-stack-v1.1.0`: Distributed storage with backup automation
- `security-stack-v1.0.0`: Identity management with Keycloak and OpenBAO

---

## Success Criteria

After completing this quickstart guide, you should have:

- ✅ Functional monitoring infrastructure with <30 minute deployment time
- ✅ Automated health monitoring and alerting system
- ✅ Self-healing infrastructure with backup and recovery capabilities  
- ✅ Day-2 operations configured for minimal manual intervention
- ✅ Scalable foundation for additional homelab services

**Total Time**: 45-60 minutes (including customization)  
**Maintenance Time**: <15 minutes per week (automated workflows)  
**Recovery Time**: <30 minutes (automated rollback and restore)