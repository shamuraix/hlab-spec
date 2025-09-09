# Homelab Infrastructure as Code Platform - Claude Context

## Project Overview
A comprehensive homelab Infrastructure as Code platform providing battle-tested templates for complex infrastructure stacks, automated day-2 operations, and minimal manual intervention. Built on Proxmox 8+ with OpenTofu, Ansible, and Kubernetes (K3s).

## Architecture
- **Virtualization**: Proxmox 8+ for VM lifecycle management
- **Infrastructure**: OpenTofu for declarative provisioning  
- **Automation**: Ansible for configuration and day-2 operations
- **Container Platform**: K3s (3 masters + etcd) with HAProxy/KeepAliveD HA
- **Monitoring**: Prometheus, Loki, Alertmanager, Grafana
- **Identity**: Keycloak, FreeIPA, OpenBAO for secrets
- **CI/CD**: AWX-Operator, EDA-Server, Gitea

## Tech Stack
- **Languages**: YAML/HCL (IaC), Python 3.11+ (automation), Bash (operations)
- **Operating Systems**: RockyLinux 9 (primary), Ubuntu Server 24.04, Debian 12
- **IaC Tools**: OpenTofu (Terraform-compatible), Packer (VM images), Ansible
- **Security**: Ansible-Lockdown (CIS Level 1 compliance), automated hardening
- **Container Platform**: K3s (Rancher), Docker, containerd
- **Load Balancing**: HAProxy + KeepAliveD (VRRP)
- **Secrets Management**: OpenBAO (Vault-compatible, MPL 2.0)
- **Monitoring Stack**: kube-prometheus-stack, Loki stack (Helm charts)
- **Testing**: Ansible Molecule, OpenTofu validate, integration tests

## Project Structure
```
templates/
├── packer/          # VM image templates (RockyLinux 9, Ubuntu 24.04, Debian 12)
│   ├── base-images/     # OS-specific base templates with hardening
│   ├── application-images/  # K3s, database, monitoring optimized images  
│   └── security-hardened/   # CIS Level 1 compliance profiles
├── opentofu/        # Infrastructure modules (proxmox-vm, k3s-cluster, networking)
└── ansible/         # Configuration roles and playbooks
    ├── roles/           # Common, K3s, applications, hardening (Ansible-Lockdown)
    └── playbooks/       # Operational workflows

k8s-manifests/       # Kubernetes application manifests
├── monitoring/      # Prometheus, Grafana, Alertmanager, Loki
├── ci-cd/          # AWX-Operator, EDA-Server, Gitea
├── identity/       # Keycloak, authentication
└── storage/        # Persistent volume configurations

scripts/
├── deployment/     # Main deployment automation
├── maintenance/    # Day-2 operations scripts
└── validation/     # Health checks and testing

specs/001-this-project-will/  # Current feature specification and planning
├── spec.md                   # Feature requirements and user stories
├── plan.md                   # Implementation plan and architecture
├── research.md               # Technology research and decisions
├── data-model.md            # Entity definitions and relationships
├── quickstart.md            # User onboarding guide
└── contracts/               # API specifications (OpenAPI)
```

## Key Commands
```bash
# Template Management
deploy-stack template list                    # List available templates
deploy-stack template describe <template-id>  # Get template details
deploy-stack template validate <config.yaml>  # Validate configuration

# Deployment Operations  
deploy-stack deploy <config.yaml>            # Deploy infrastructure stack
deploy-stack status <deployment-name>        # Check deployment status
deploy-stack update <deployment-name>        # Update to new template version
deploy-stack rollback <deployment-name>      # Rollback deployment

# Day-2 Operations
deploy-stack workflow create <deployment>    # Create operational workflow
deploy-stack backup <deployment>             # Manual backup operation
deploy-stack scale <deployment>              # Scale infrastructure components

# Management Operations
manage-infrastructure health-check           # System-wide health validation
manage-infrastructure cleanup                # Resource cleanup and optimization
manage-infrastructure backup-all             # Comprehensive backup operation
```

## Core Entities
1. **Infrastructure Template**: Reusable IaC definitions with parameters and constraints
2. **Deployment**: Instantiated template with user configuration and state tracking  
3. **Configuration Parameter**: Type-safe, validated inputs with security constraints
4. **Operational Workflow**: Automated day-2 operations (backup, update, scale, health)
5. **Template Catalog**: Searchable repository with version management

## Development Patterns
- **Test-First**: Template validation → deployment test → implementation
- **Idempotent**: All operations safe for repeated execution
- **Library-First**: Each component as reusable module/role
- **Security-First**: Encrypted secrets, least privilege, automated security updates
- **GitOps**: Infrastructure as code in version control with automated deployment

## Common Tasks
- Creating new infrastructure templates with proper validation
- Implementing day-2 operational workflows (backup, update, scale)
- Adding monitoring and alerting for deployed services
- Writing integration tests for infrastructure components
- Documenting template usage and configuration options

## Recent Changes
- Initial project specification and architecture planning completed
- Technology research and tooling decisions documented  
- API contracts defined for template catalog and deployment management
- Data model designed for infrastructure entities and relationships
- Quickstart guide created for monitoring stack deployment scenario

## Performance Goals
- Sub-30 minute deployment time for basic infrastructure stacks
- Automated scaling for K3s workloads based on resource utilization
- Sub-30 minute recovery time with automated rollback capabilities
- <15 minutes weekly maintenance via automated workflows

## Security Considerations
- OpenBAO integration for secrets management (no plaintext secrets)
- TLS encryption for all inter-service communication
- Network policies and RBAC for K3s workloads  
- Automated security patching via Ansible playbooks
- Backup encryption and off-site storage via S3

This is a production-ready homelab platform prioritizing automation, security, and operational simplicity while maintaining enterprise-grade capabilities.