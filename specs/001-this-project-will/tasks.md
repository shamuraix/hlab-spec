# Tasks: Homelab Infrastructure as Code Platform

**Input**: Design documents from `/home/chodson/Projects/hlab-spec/specs/001-this-project-will/`
**Prerequisites**: plan.md (required), research.md, data-model.md, contracts/, quickstart.md

## Execution Flow (main)
```
1. Load plan.md from feature directory
   → Extract: OpenTofu, Ansible, Packer, K3s stack, CLI libraries
2. Load design documents:
   → data-model.md: 5 core entities → model tasks
   → contracts/: 2 API contracts → contract test tasks
   → quickstart.md: monitoring stack deployment → integration test
3. Generate tasks by category:
   → Setup: project structure, dependencies, linting
   → Tests: contract tests, integration tests (TDD)
   → Core: Packer templates, OpenTofu modules, Ansible roles, CLI tools
   → Integration: API services, template validation, health checks
   → Polish: unit tests, documentation, performance validation
4. Apply task rules:
   → Different files/modules = mark [P] for parallel
   → Shared infrastructure = sequential (no [P])
   → Tests before implementation (TDD)
5. Total: 48 numbered tasks (T001-T048)
```

## Format: `[ID] [P?] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- Include exact file paths in descriptions

## Path Conventions
Infrastructure project structure:
- **Templates**: `templates/{packer,opentofu,ansible}/`
- **Manifests**: `k8s-manifests/`
- **Scripts**: `scripts/{deployment,maintenance,validation}/`
- **Tests**: `tests/{integration,validation,performance}/`

---

## Phase 3.1: Setup

- [ ] **T001** Create project directory structure per implementation plan
  - Create `templates/{packer,opentofu,ansible}/` with OS-specific subdirectories
  - Create `k8s-manifests/{monitoring,ci-cd,identity,storage}/`
  - Create `scripts/{deployment,maintenance,validation}/`
  - Create `tests/{integration,validation,performance}/`

- [ ] **T002** Initialize infrastructure project dependencies
  - Install OpenTofu, Packer, Ansible, K3s CLI tools
  - Configure Ansible-Lockdown roles for CIS Level 1 compliance
  - Set up Python 3.11+ virtual environment for automation scripts

- [ ] **T003** [P] Configure linting and validation tools
  - Set up HCL/YAML linting (terraform fmt, ansible-lint)
  - Configure Python linting (ruff, black)
  - Add pre-commit hooks for infrastructure code validation

---

## Phase 3.2: Tests First (TDD) ⚠️ MUST COMPLETE BEFORE 3.3
**CRITICAL: These tests MUST be written and MUST FAIL before ANY implementation**

### Contract Tests
- [ ] **T004** [P] Contract test GET /templates API in `tests/contract/test_template_catalog_api.py`
  - Test template listing, filtering, search functionality
  - Validate response schemas against OpenAPI spec

- [ ] **T005** [P] Contract test POST /templates/{id}/validate API in `tests/contract/test_template_validation.py`
  - Test template parameter validation
  - Validate error responses and success cases

- [ ] **T006** [P] Contract test deployment management APIs in `tests/contract/test_deployment_api.py`
  - Test create, read, update, delete deployment operations
  - Test workflow management and status tracking

### Integration Tests
- [ ] **T007** [P] Integration test monitoring stack deployment in `tests/integration/test_monitoring_deployment.py`
  - Test complete monitoring stack deployment from quickstart guide
  - Validate all services are accessible and healthy

- [ ] **T008** [P] Integration test Packer image build workflow in `tests/integration/test_packer_build.py`
  - Test RockyLinux 9, Ubuntu 24.04, Debian 12 image creation
  - Validate CIS Level 1 hardening is applied

- [ ] **T009** [P] Integration test OpenTofu infrastructure provisioning in `tests/integration/test_opentofu_deploy.py`
  - Test VM provisioning, K3s cluster deployment, networking setup
  - Validate infrastructure state management

- [ ] **T010** [P] Integration test Ansible configuration management in `tests/integration/test_ansible_config.py`
  - Test day-2 operations: backup, update, scaling workflows
  - Validate idempotent execution and error handling

---

## Phase 3.3: Core Implementation (ONLY after tests are failing)

### Data Models and Core Entities
- [ ] **T011** [P] Infrastructure Template model in `src/models/infrastructure_template.py`
  - Implement template schema, validation rules, version management
  - Support OS variants and hardening profiles

- [ ] **T012** [P] Deployment model in `src/models/deployment.py`
  - Implement deployment state machine, configuration management
  - State transitions: pending → deploying → deployed → failed/updating

- [ ] **T013** [P] Configuration Parameter model in `src/models/configuration_parameter.py`
  - Type-safe parameter definitions with constraints
  - Validation logic for different parameter types

- [ ] **T014** [P] Operational Workflow model in `src/models/operational_workflow.py`
  - Workflow definitions for backup, update, scale, health_check operations
  - Retry policies and notification configurations

- [ ] **T015** [P] Template Catalog model in `src/models/template_catalog.py`
  - Template discovery, search, and metadata management
  - Version compatibility and dependency tracking

### Packer Templates
- [ ] **T016** [P] RockyLinux 9 base image template in `templates/packer/base-images/rockylinux-9/`
  - HCL template for Proxmox vsphere-iso builder
  - Cloud-init, SSH key management, reduced footprint optimization

- [ ] **T017** [P] Ubuntu Server 24.04 base image template in `templates/packer/base-images/ubuntu-server-24.04/`
  - LTS optimization, package management consistency
  - Compatible with RockyLinux template patterns

- [ ] **T018** [P] Debian 12 base image template in `templates/packer/base-images/debian-12/`
  - Minimal footprint configuration for containerized workloads
  - Consistent SSH and cloud-init setup

- [ ] **T019** [P] CIS Level 1 hardening provisioner in `templates/packer/security-hardened/cis-level1/`
  - Ansible-Lockdown role integration for all OS variants
  - OS-specific hardening profiles (rocky-linux-cis-l1, ubuntu-cis-l1, debian-cis-l1)

- [ ] **T020** [P] K3s node application image in `templates/packer/application-images/k3s-node/`
  - Pre-install K3s dependencies, container runtime
  - OS-specific optimizations for Kubernetes workloads

### OpenTofu Infrastructure Modules
- [ ] **T021** [P] Proxmox VM module in `templates/opentofu/modules/proxmox-vm/`
  - VM provisioning with cloud-init integration
  - Support for different OS templates and resource specifications

- [ ] **T022** [P] K3s cluster module in `templates/opentofu/modules/k3s-cluster/`
  - 3-master HA cluster with embedded etcd
  - Worker node scaling and load balancer integration

- [ ] **T023** [P] Networking module in `templates/opentofu/modules/networking/`
  - HAProxy + KeepAliveD setup for K3s API HA
  - Virtual IP management and health checks

### Ansible Roles and Playbooks
- [ ] **T024** [P] Common system configuration role in `templates/ansible/roles/common/`
  - Base system setup, user management, SSH configuration
  - OS-agnostic tasks with variant-specific implementations

- [ ] **T025** [P] K3s deployment role in `templates/ansible/roles/k3s/`
  - K3s installation, cluster initialization, node joining
  - etcd backup configuration and certificate management

- [ ] **T026** [P] Applications deployment role in `templates/ansible/roles/applications/`
  - K8s application deployment via manifests
  - Service health checks and rollback procedures

- [ ] **T027** [P] Day-2 operations playbooks in `templates/ansible/playbooks/`
  - Backup, update, scaling, maintenance workflows
  - Error handling and notification integration

### Kubernetes Application Manifests
- [ ] **T028** [P] Monitoring stack manifests in `k8s-manifests/monitoring/`
  - Prometheus, Grafana, Alertmanager, Loki deployment configurations
  - Persistent volume claims and service configurations

- [ ] **T029** [P] CI/CD stack manifests in `k8s-manifests/ci-cd/`
  - AWX-Operator, EDA-Server, Gitea deployment configurations
  - Integration with identity and secrets management

- [ ] **T030** [P] Identity management manifests in `k8s-manifests/identity/`
  - Keycloak deployment with database persistence
  - OpenBAO integration for secrets management

### CLI Tools Implementation
- [ ] **T031** deploy-stack CLI tool in `scripts/deployment/deploy-stack.py`
  - Template discovery, validation, deployment commands
  - Status monitoring, endpoint listing, health checks

- [ ] **T032** manage-infrastructure CLI tool in `scripts/maintenance/manage-infrastructure.py`
  - Day-2 operations interface: backup, update, scale operations
  - System-wide health validation and cleanup

- [ ] **T033** template-generator CLI tool in `scripts/validation/template-generator.py`
  - Template customization and parameter generation
  - Validation and testing support

---

## Phase 3.4: Integration

### API Services
- [ ] **T034** Template Catalog API service in `src/services/template_catalog_service.py`
  - REST API implementation for template discovery and validation
  - Integration with template storage and metadata

- [ ] **T035** Deployment Management API service in `src/services/deployment_service.py`
  - Deployment lifecycle management API
  - State tracking and workflow orchestration

- [ ] **T036** Infrastructure validation service in `src/services/validation_service.py`
  - Template parameter validation, resource requirement checks
  - Security policy validation and compliance checks

### Core Integration
- [ ] **T037** OpenTofu state management integration
  - State backend configuration, locking, backup
  - Integration with deployment lifecycle

- [ ] **T038** Ansible execution integration
  - Playbook execution, inventory management
  - Integration with deployment status and logging

- [ ] **T039** Packer build automation
  - Automated image building pipeline
  - Integration with template updates and versioning

- [ ] **T040** Health monitoring and alerting
  - Deployment health checks, metric collection
  - Integration with monitoring stack and notifications

---

## Phase 3.5: Polish

### Unit Tests
- [ ] **T041** [P] Unit tests for template validation in `tests/unit/test_template_validation.py`
  - Parameter constraint validation, schema compliance
  - OS support and hardening profile validation

- [ ] **T042** [P] Unit tests for deployment state machine in `tests/unit/test_deployment_states.py`
  - State transition validation, error handling
  - Configuration validation and persistence

- [ ] **T043** [P] Unit tests for CLI command parsing in `tests/unit/test_cli_commands.py`
  - Command-line argument validation, help text
  - Integration with underlying services

### Performance and Documentation
- [ ] **T044** Performance tests for deployment workflows in `tests/performance/test_deployment_performance.py`
  - Validate <30 minute deployment time for basic stacks
  - Resource usage optimization and scaling tests

- [ ] **T045** [P] Update template documentation in `docs/templates.md`
  - Template usage guides, parameter references
  - OS-specific considerations and hardening options

- [ ] **T046** [P] Update API documentation in `docs/api.md`
  - OpenAPI specification updates, example usage
  - Integration guides and troubleshooting

### Final Integration and Cleanup
- [ ] **T047** Remove duplication and refactor common patterns
  - Consolidate shared configuration, eliminate code duplication
  - Optimize resource usage and performance

- [ ] **T048** Run quickstart validation and manual testing
  - Execute complete quickstart guide scenarios
  - Validate all user workflows and error handling

---

## Dependencies

### Critical Path
- Tests (T004-T010) before implementation (T011-T048)
- Models (T011-T015) before services (T034-T036)
- Infrastructure templates (T016-T030) before CLI tools (T031-T033)
- Core implementation (T011-T033) before integration (T034-T040)
- Integration complete before polish (T041-T048)

### Blocking Relationships
- T011 blocks T034, T035 (template models before API services)
- T016-T020 block T008 (Packer templates before integration tests)
- T021-T023 block T009 (OpenTofu modules before infrastructure tests)
- T031-T033 block T007 (CLI tools before deployment tests)
- T037-T040 block T044 (integration before performance tests)

---

## Parallel Execution Examples

### Phase 3.2 - All Tests in Parallel
```bash
# Launch contract tests together (different files, no dependencies):
Task: "Contract test GET /templates API in tests/contract/test_template_catalog_api.py"
Task: "Contract test POST /templates/{id}/validate API in tests/contract/test_template_validation.py"
Task: "Contract test deployment APIs in tests/contract/test_deployment_api.py"

# Launch integration tests together:
Task: "Integration test monitoring deployment in tests/integration/test_monitoring_deployment.py"
Task: "Integration test Packer builds in tests/integration/test_packer_build.py"
Task: "Integration test OpenTofu deploy in tests/integration/test_opentofu_deploy.py"
```

### Phase 3.3 - Core Models in Parallel
```bash
# Launch all data models together (independent files):
Task: "Infrastructure Template model in src/models/infrastructure_template.py"
Task: "Deployment model in src/models/deployment.py"
Task: "Configuration Parameter model in src/models/configuration_parameter.py"
Task: "Operational Workflow model in src/models/operational_workflow.py"
Task: "Template Catalog model in src/models/template_catalog.py"
```

### Phase 3.3 - Packer Templates in Parallel
```bash
# Launch OS template creation together (independent builds):
Task: "RockyLinux 9 template in templates/packer/base-images/rockylinux-9/"
Task: "Ubuntu 24.04 template in templates/packer/base-images/ubuntu-server-24.04/"
Task: "Debian 12 template in templates/packer/base-images/debian-12/"
Task: "CIS Level 1 hardening in templates/packer/security-hardened/cis-level1/"
```

---

## Notes

### Critical Success Factors
- **TDD Enforcement**: All tests (T004-T010) must fail before implementation begins
- **OS Support**: All templates must support RockyLinux 9, Ubuntu 24.04, Debian 12
- **Security**: CIS Level 1 hardening applied to all base images
- **Performance**: <30 minute deployment time for basic infrastructure stacks
- **Observability**: Comprehensive logging, monitoring, and health checks

### Implementation Guidelines
- **[P] tasks** = different files/modules, no dependencies
- **Sequential tasks** = shared files or dependent operations  
- **Commit after each task** for proper TDD cycle tracking
- **Validate tests fail** before implementing functionality
- **Real infrastructure testing** using actual Proxmox and K3s clusters

### Quality Gates
- All contract tests passing before API implementation
- All integration tests passing before production deployment
- Performance requirements met before final validation
- Documentation updated before release
- Security compliance validated throughout implementation

**Total Estimated Time**: 8-12 weeks for complete implementation
**Parallel Execution Potential**: ~60% of tasks can run in parallel during peak development phases