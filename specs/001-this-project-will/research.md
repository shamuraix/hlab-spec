# Research: Infrastructure Platform Integration Patterns

**Status**: Complete  
**Date**: 2025-09-09

## Summary
Comprehensive research into infrastructure automation patterns for homelab IaC platform covering virtualization, infrastructure provisioning, container orchestration, automation, security, monitoring, and disaster recovery.

---

## 1. Operating System Template Strategy

**Decision**: Use RockyLinux 9 as primary base template with Ubuntu Server 24.04 and Debian 12 as additional variants, following VMware Packer examples structure with reduced footprint optimization.

**Rationale**:
- RockyLinux 9 provides enterprise-grade stability with RHEL compatibility for homelab environments
- Ubuntu Server 24.04 LTS offers 10-year support lifecycle with broad application compatibility  
- Debian 12 provides minimal resource footprint and maximum stability for containerized workloads
- VMware Packer examples provide proven enterprise template patterns adaptable to Proxmox
- Reduced footprint approach minimizes resource consumption in resource-constrained homelab environments

**Alternatives Considered**:
- CentOS Stream: Less stable than RockyLinux for production-like homelab environments
- AlmaLinux: Similar to RockyLinux but less widespread community adoption
- Ubuntu 22.04: Shorter remaining support lifecycle compared to 24.04 LTS
- Single OS approach: Reduces flexibility for different workload requirements

**Implementation Notes**:
- Follow VMware Packer examples HCL structure adapted for Proxmox vsphere-iso builder
- Implement consistent cloud-init and SSH key management across all OS variants
- Optimize images for minimal resource usage while maintaining functionality
- Use consistent package management and update strategies per OS family

---

## 2. Security Hardening Integration

**Decision**: Integrate Ansible-Lockdown roles for automated CIS Level 1 compliance hardening during template creation and deployment.

**Rationale**:
- Ansible-Lockdown provides mature, tested hardening roles for RockyLinux, Ubuntu, and Debian
- CIS Level 1 benchmarks provide essential security baseline without impacting functionality
- Automated hardening ensures consistent security posture across all deployments
- Integration during Packer build process provides secure-by-default templates
- Granular control through variables allows customization for different security requirements

**Alternatives Considered**:
- CIS Level 2+ hardening: More restrictive, may impact homelab functionality and compatibility
- STIG compliance: Excessive complexity for homelab environments, government-specific
- Manual hardening scripts: More error-prone and less comprehensive than established frameworks
- OpenSCAP: More complex integration and less Ansible-native approach
- Custom security roles: Requires significant development effort and security expertise

**Implementation Notes**:
- Install Ansible-Lockdown roles during Packer provisioning phase
- Configure OS-specific CIS Level 1 hardening profiles (rocky-linux-cis-l1, ubuntu-cis-l1, debian-cis-l1)
- Implement audit-first approach to validate compliance before deployment
- Provide variable overrides for homelab-specific functionality requirements
- Focus on essential security controls that don't impact operational flexibility

---

## 3. Proxmox 8+ API Integration Patterns

**Decision**: Use Proxmox VE 8.x with REST API integration via `pvesh` tool and direct HTTP API calls for VM lifecycle management.

**Rationale**: 
- Proxmox VE 8 (based on Debian 12) provides stable, mature API with comprehensive VM lifecycle coverage
- Built-in `pvesh` command-line tool offers complete REST API exposure with automatic cluster proxying
- JSON-based responses with UPID task tracking enable reliable automation workflows
- Enhanced VM shutdown handling with QEMU guest agent fallback improves reliability

**Alternatives Considered**:
- VMware vSphere: Cost prohibitive for homelab environments, licensing complexity
- oVirt/RHV: More complex enterprise-focused architecture, higher resource requirements
- libvirt directly: Lower-level API requiring significant custom tooling development

**Implementation Notes**:
- Enable QEMU guest agent on all VMs for proper lifecycle management
- Use VirtIO SCSI with single controller and Write-back cache with Discard for performance
- Implement TLS certificate verification for external integrations
- Plan for task tracking using UPID for asynchronous operations

---

## 2. OpenTofu vs Terraform Compatibility

**Decision**: Adopt OpenTofu as the primary IaC tool for homelab environments.

**Rationale**:
- Drop-in replacement for Terraform with identical syntax and module compatibility
- MPL 2.0 open-source license provides long-term certainty vs. Terraform's BUSL licensing changes
- Access to 3,900+ providers and 23,600+ modules from Terraform ecosystem
- No learning curve for existing Terraform users
- Community-driven development under Linux Foundation stewardship

**Alternatives Considered**:
- Terraform: BUSL licensing creates potential vendor lock-in concerns for production use
- Pulumi: Different programming paradigm increases learning curve and complexity
- CDK for Terraform: Additional abstraction layer adds unnecessary complexity for homelab use

**Implementation Notes**:
- Migration from Terraform is seamless - existing `.tf` files work without modification
- All Terraform providers maintain full compatibility
- Consider Terragrunt for improved workflow management and DRY configurations
- Implement semantic versioning for modules and maintain backwards compatibility

---

## 3. K3s HA Deployment Patterns

**Decision**: Deploy K3s with embedded etcd in a 3-master node configuration with external load balancer.

**Rationale**:
- Embedded etcd eliminates external database dependency while maintaining HA capabilities
- Odd number of masters (3) ensures etcd quorum maintenance and prevents split-brain scenarios
- Simpler operational model compared to external etcd clusters
- Built-in snapshot backup capabilities with S3 integration for disaster recovery
- Lower resource requirements suitable for homelab environments

**Alternatives Considered**:
- External etcd cluster: Added complexity with more moving parts, additional failure points
- Single-master with external DB: Creates single point of failure, not truly HA
- 5+ master setup: Unnecessary resource overhead and increased complexity for homelab scale

**Implementation Notes**:
- First master initialization: `--cluster-init --token <token> --tls-san <load-balancer-ip>`
- Additional masters join via: `--server https://<load-balancer>:6443 --token <token>`
- Ensure ports 2379, 2380 (etcd) and 6443 (API) are accessible between nodes
- Configure automated etcd snapshots with S3 backup storage

---

## 4. HAProxy + KeepAliveD Configuration

**Decision**: Deploy HAProxy and Keepalived on dedicated nodes (not master nodes) for Kubernetes API high availability.

**Rationale**:
- Separating load balancers from master nodes prevents conflicts with K8s components
- VRRP provides automatic failover with virtual IP management
- HAProxy offers robust TCP load balancing with health checks for K8s API
- Containerized deployment with Docker simplifies management and updates
- Proven pattern for homelab HA implementations with minimal resource overhead

**Alternatives Considered**:
- Cloud load balancers: Not applicable for on-premises homelab environments
- Software load balancers on master nodes: Potential conflicts with kube-proxy and other K8s components
- Hardware load balancers: Cost prohibitive and unnecessary complexity for homelab

**Implementation Notes**:
- Deploy on minimum 2 dedicated nodes for load balancer HA
- Configure virtual IP (VIP) that floats between load balancer nodes using VRRP
- HAProxy frontend on port 6443 with backend servers pointing to K3s masters
- Use Docker containers for both HAProxy and Keepalived for easier management

---

## 5. Ansible Automation Patterns

**Decision**: Implement Ansible Automation Platform approach with focus on idempotent playbooks and Event-Driven Ansible for Day-2 operations.

**Rationale**:
- Idempotent modules ensure safe repeated execution without configuration drift
- 2024-2025 enhancements include AI-assisted code generation capabilities
- Event-Driven Ansible enables reactive automation scenarios for proactive maintenance
- Strong integration with infrastructure provisioning workflows
- Comprehensive Day-2 operations support for patching, compliance, and scaling

**Alternatives Considered**:
- Puppet: Agent-based architecture adds complexity and resource overhead
- Chef: Ruby DSL has steeper learning curve compared to YAML-based Ansible
- SaltStack: More complex event system and higher operational complexity

**Implementation Notes**:
- Structure playbooks declaratively with proper conditionals and handlers
- Use Ansible Vault for sensitive data management and secrets handling
- Implement proper error handling and rollback mechanisms in critical playbooks
- Leverage roles and collections for code reusability and maintainability

---

## 6. OpenBAO Integration Patterns

**Decision**: Deploy OpenBAO with External Secrets Operator (ESO) integration pattern for Kubernetes secrets management.

**Rationale**:
- MPL 2.0 license provides long-term open-source certainty without licensing concerns
- ESO provides mature, cloud-native integration with Kubernetes
- Supports dynamic secrets, PKI, and multiple storage backends
- Native Kubernetes authentication methods available for seamless integration
- Maintains HashiCorp Vault compatibility and operational experience

**Alternatives Considered**:
- HashiCorp Vault: BUSL licensing creates concerns for production and commercial use cases
- Native Kubernetes secrets: Insufficient security with base64 encoding stored in etcd
- Cloud provider secret managers: Creates vendor lock-in and doesn't align with on-premises approach

**Implementation Notes**:
- Deploy OpenBAO in HA mode with pod affinities and auto-unseal capabilities
- Use External Secrets Operator v0.16.1+ with OpenBao v2.2.0+ for compatibility
- Configure Kubernetes authentication method for pod service accounts
- Implement ephemeral in-memory secret volumes to avoid durable storage

---

## 7. Comprehensive Monitoring Stack Deployment

**Decision**: Deploy kube-prometheus-stack with Loki stack using Helm charts for comprehensive observability.

**Rationale**:
- Production-ready deployment with pre-configured alerting rules and best practices
- Native Kubernetes integration with CRDs and operators for automated management
- Grafana provides unified dashboard for metrics, logs, and alerts correlation
- Loki offers cost-effective log aggregation with LogQL querying capabilities
- Active community maintenance with regular updates and security patches

**Alternatives Considered**:
- ELK/EFK stack: More resource intensive, requires additional infrastructure complexity
- Jaeger/Zipkin for tracing: Additional complexity without clear benefit for homelab scale
- Cloud-native solutions: Creates vendor lock-in and recurring costs

**Implementation Notes**:
- Use Helm charts: `prometheus-community/kube-prometheus-stack` and `grafana/loki`
- Configure Loki as additional datasource in Grafana for unified observability
- Deploy Promtail for log collection from pods and nodes
- Set up Pod Priority Classes for core monitoring components to ensure stability

---

## 8. Backup and Disaster Recovery Patterns

**Decision**: Implement multi-layered backup strategy with automated K3s etcd snapshots, persistent volume backups, and Infrastructure as Code repository backup.

**Rationale**:
- K3s native etcd snapshots provide cluster state recovery capabilities
- S3 integration enables off-site disaster recovery storage with cost-effective scaling
- GitOps approach ensures infrastructure reproducibility and version control
- VM-level backups complement application-level protection for comprehensive coverage
- Automated testing validates backup integrity and recovery procedures

**Alternatives Considered**:
- Application-specific backup tools: Fragmented approach creating operational complexity
- Cloud-native backup services: Creates vendor dependency and recurring costs
- Manual backup processes: Error-prone, inconsistent, and doesn't scale

**Implementation Notes**:
- Enable automated etcd snapshots with S3 storage and retention policies
- Configure S3 storage for snapshot uploads with proper encryption
- Implement cluster resource backup to Git repository for GitOps workflows
- Integrate with Proxmox backup solutions for comprehensive VM protection

---

## Architecture Decision Summary

The research validates the technical approach outlined in the plan:

1. **Proxmox 8+** provides robust virtualization platform with mature API
2. **OpenTofu** offers long-term open-source alternative to Terraform
3. **K3s with embedded etcd** simplifies HA while maintaining reliability
4. **HAProxy + KeepAliveD** provides proven load balancing and failover
5. **Ansible** remains the preferred automation platform with enhanced capabilities
6. **OpenBAO** ensures secure secrets management without licensing concerns
7. **Prometheus + Loki** stack provides comprehensive observability
8. **Multi-layered backup** strategy ensures data protection and disaster recovery

All decisions align with homelab requirements for operational simplicity, cost-effectiveness, and long-term maintainability while providing enterprise-grade capabilities.