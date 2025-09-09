# Implementation Plan: Homelab Infrastructure as Code Platform

**Branch**: `001-this-project-will` | **Date**: 2025-09-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/home/chodson/Projects/hlab-spec/specs/001-this-project-will/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path
   → If not found: ERROR "No feature spec at {path}"
2. Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Detect Project Type from context (web=frontend+backend, mobile=app+api)
   → Set Structure Decision based on project type
3. Evaluate Constitution Check section below
   → If violations exist: Document in Complexity Tracking
   → If no justification possible: ERROR "Simplify approach first"
   → Update Progress Tracking: Initial Constitution Check
4. Execute Phase 0 → research.md
   → If NEEDS CLARIFICATION remain: ERROR "Resolve unknowns"
5. Execute Phase 1 → contracts, data-model.md, quickstart.md, agent-specific template file (e.g., `CLAUDE.md` for Claude Code, `.github/copilot-instructions.md` for GitHub Copilot, or `GEMINI.md` for Gemini CLI).
6. Re-evaluate Constitution Check section
   → If new violations: Refactor design, return to Phase 1
   → Update Progress Tracking: Post-Design Constitution Check
7. Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
8. STOP - Ready for /tasks command
```

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
A comprehensive homelab Infrastructure as Code platform that provides battle-tested templates for complex infrastructure stacks, automated day-2 operations, and minimal manual intervention. Built on Proxmox 8+ with Packer, OpenTofu, Ansible, and Kubernetes (K3s) supporting monitoring, CI/CD, identity management, and storage solutions.

## Technical Context
**Language/Version**: YAML/HCL for IaC definitions, Python 3.11+ for automation scripts, Bash for operational scripts  
**Primary Dependencies**: OpenTofu, Ansible, Packer, K3s, HAProxy, KeepAliveD, Ansible-Lockdown  
**Storage**: Proxmox storage for VMs, Kubernetes persistent volumes for applications, shared storage for backups  
**Testing**: Ansible molecule for role testing, terraform validate for syntax, integration tests for end-to-end workflows  
**Target Platform**: Proxmox 8+ hypervisor, Linux VMs (RockyLinux 9, Ubuntu Server 24.04, Debian 12), Kubernetes clusters  
**Project Type**: Infrastructure/DevOps - determines modular template structure  
**Performance Goals**: Sub-30 minute deployment time for basic stacks, automated scaling for K3s workloads  
**Constraints**: HA requirements for critical services, security-first approach with secrets management, resource efficiency  
**Scale/Scope**: Support 10-50 VM deployments, 3-10 Kubernetes namespaces, 5-20 infrastructure templates

**Platform Architecture**:
- Proxmox 8+ for virtualization platform
- Packer for image templating and standardization
- OpenTofu for Infrastructure deployment and state management
- Ansible for deployments and day 2 operations
- Kubernetes via K3s from Rancher with 3 masters + etcd
- HA setup with HAProxy + KeepAliveD for load balancing/failover

**Initial Workloads**:
- **K3s Applications**: AWX-Operator, EDA-Server, Prometheus, Alertmanager, Loki, Keycloak, Gitea, Headlamp
- **VM Services**: PowerDNS, FreeIPA, OpenBAO cluster, Nexus Community Edition

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Simplicity**:
- Projects: 3 (infrastructure templates, automation scripts, documentation) (at max limit)
- Using framework directly? (OpenTofu modules directly, Ansible roles without wrappers)
- Single data model? (Unified configuration schema across all templates)
- Avoiding patterns? (Direct tool usage without unnecessary abstraction layers)

**Architecture**:
- EVERY feature as library? (Each infrastructure component as reusable module/role)
- Libraries listed: 
  - packer-templates (VM image creation + standardization)
  - opentofu-modules (infrastructure provisioning + state management)  
  - ansible-playbooks (configuration management + day-2 operations)
  - k3s-manifests (Kubernetes application deployment + configuration)
- CLI per library: 
  - deploy-stack --help/--version/--format (main deployment interface)
  - manage-infrastructure --help/--version/--format (day-2 operations)
  - template-generator --help/--version/--format (template customization)
- Library docs: llms.txt format planned for each module directory

**Testing (NON-NEGOTIABLE)**:
- RED-GREEN-Refactor cycle enforced? (Template validation → Deployment test → Refactor)
- Git commits show tests before implementation? (Test plans before template creation)
- Order: Contract→Integration→E2E→Unit strictly followed? (API contracts → Full stack → Component testing)
- Real dependencies used? (Actual Proxmox, real K3s clusters for testing)
- Integration tests for: new templates, infrastructure changes, cross-service dependencies
- FORBIDDEN: Template deployment without validation, skipping test phases

**Observability**:
- Structured logging included? (Ansible/OpenTofu output capture, centralized logging)
- Frontend logs → backend? (Template deployment logs → central monitoring)
- Error context sufficient? (Failed deployment details, rollback procedures)

**Versioning**:
- Version number assigned? (1.0.0 - MAJOR.MINOR.BUILD)
- BUILD increments on every change? (Template updates increment build)
- Breaking changes handled? (Parallel deployments, migration procedures)

## Project Structure

### Documentation (this feature)
```
specs/001-this-project-will/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
└── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
```

### Source Code (repository root)
```
# Infrastructure as Code project structure
templates/
├── packer/
│   ├── base-images/
│   │   ├── rockylinux-9/           # Primary base template
│   │   ├── ubuntu-server-24.04/    # Ubuntu LTS template
│   │   └── debian-12/              # Debian stable template
│   ├── application-images/
│   │   ├── k3s-node/               # K3s optimized images per OS
│   │   ├── database/               # Database server images
│   │   └── monitoring/             # Monitoring stack images
│   └── security-hardened/
│       ├── cis-level1/             # CIS Level 1 baseline hardening
│       └── custom-profiles/        # Organization-specific profiles
├── opentofu/
│   ├── modules/
│   │   ├── proxmox-vm/
│   │   ├── k3s-cluster/
│   │   └── networking/
│   └── environments/
└── ansible/
    ├── roles/
    │   ├── common/
    │   ├── k3s/
    │   ├── applications/
    │   └── hardening/              # Ansible-Lockdown integration
    │       ├── rocky-linux-cis-l1/     # CIS Level 1 hardening
    │       ├── ubuntu-cis-l1/          # CIS Level 1 hardening
    │       └── debian-cis-l1/          # CIS Level 1 hardening
    └── playbooks/

k8s-manifests/
├── monitoring/
├── ci-cd/
├── identity/
└── storage/

scripts/
├── deployment/
├── maintenance/
└── validation/

tests/
├── integration/
├── validation/
└── performance/
```

**Structure Decision**: Infrastructure project - template-based modular structure for maximum reusability

## Phase 0: Outline & Research
1. **Extract unknowns from Technical Context** above:
   - Research Proxmox 8+ API integration patterns and best practices
   - Investigate OpenTofu vs Terraform compatibility and migration path  
   - Analyze K3s HA deployment patterns with etcd clustering
   - Study HAProxy + KeepAliveD configuration for K3s API load balancing
   - Research Ansible automation patterns for day-2 operations
   - Investigate secrets management integration (OpenBAO) with K3s
   - Study monitoring stack integration (Prometheus/Loki/Alertmanager)
   - Analyze backup and disaster recovery patterns for K3s and VMs

2. **Generate and dispatch research agents**:
   ```
   Task: "Research Proxmox 8+ automation patterns for VM lifecycle management"
   Task: "Find OpenTofu best practices for infrastructure state management and modules"
   Task: "Research K3s HA deployment with 3 masters and external load balancer configuration"
   Task: "Study HAProxy + KeepAliveD setup for Kubernetes API high availability"
   Task: "Find Ansible patterns for idempotent infrastructure management and day-2 operations"
   Task: "Research OpenBAO integration patterns with Kubernetes for secrets management"
   Task: "Study comprehensive monitoring stack deployment (Prometheus/Loki/Alertmanager) on K3s"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all platform integration patterns and best practices documented

## Phase 1: Design & Contracts
*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Infrastructure Template: schema, parameters, dependencies
   - Deployment Configuration: environment-specific overrides
   - Service Definitions: K8s manifests, VM specifications
   - Operational Workflows: backup, update, scaling procedures

2. **Generate API contracts** from functional requirements:
   - Template catalog interface (list, describe, validate templates)
   - Deployment management API (deploy, update, rollback operations)
   - Monitoring integration contracts (health checks, metrics collection)
   - Day-2 operation interfaces (backup, scaling, maintenance)
   - Output structured schemas to `/contracts/`

3. **Generate contract tests** from contracts:
   - Template validation tests (schema compliance, dependency checks)
   - Deployment workflow tests (end-to-end automation validation)
   - Integration tests for service dependencies
   - Tests must fail initially (no implementation yet)

4. **Extract test scenarios** from user stories:
   - Complete monitoring stack deployment scenario
   - Infrastructure update with data preservation
   - Template customization with security validation
   - Automated day-2 operations execution

5. **Update agent file incrementally** (O(1) operation):
   - Run `/scripts/update-agent-context.sh claude` for Claude Code
   - Add infrastructure-specific context and tooling knowledge
   - Include OpenTofu, Ansible, Packer patterns
   - Update with K3s and Proxmox operational knowledge
   - Keep under 150 lines for efficiency

**Output**: data-model.md, /contracts/*, failing validation tests, quickstart.md, CLAUDE.md

## Phase 2: Task Planning Approach
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Task Generation Strategy**:
- Load `/templates/tasks-template.md` as base
- Generate tasks from infrastructure components and dependencies
- Each template → validation + deployment task [P]
- Each service → configuration + integration task [P]
- Each workflow → automation + testing task
- Implementation tasks organized by dependency order

**Ordering Strategy**:
- Infrastructure-first: Base images → VMs → Networking → K3s cluster
- Dependency order: Core services → Applications → Monitoring → CI/CD
- Mark [P] for parallel execution (independent infrastructure components)
- Sequential for dependent services (DNS before identity, identity before applications)

**Estimated Output**: 40-50 numbered, dependency-ordered tasks covering:
- Packer image creation (8-12 tasks - includes 3 OS variants + hardening)
- OpenTofu infrastructure modules (8-12 tasks) 
- Ansible automation playbooks (12-18 tasks - includes hardening roles)
- K3s application deployments (12-18 tasks)

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)  
**Phase 4**: Implementation (execute infrastructure templates following constitutional principles)  
**Phase 5**: Validation (deployment testing, operational verification, performance validation)

## Complexity Tracking
*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 3 projects (at limit) | Infrastructure separation needed | Combining would create monolithic complexity |

## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [x] Phase 0: Research complete (/plan command) ✅
- [x] Phase 1: Design complete (/plan command) ✅
- [x] Phase 2: Task planning complete (/plan command - describe approach only) ✅
- [ ] Phase 3: Tasks generated (/tasks command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS ✅
- [x] Post-Design Constitution Check: PASS ✅
- [x] All NEEDS CLARIFICATION resolved ✅
- [x] Complexity deviations documented ✅

**Artifacts Generated**:
- [x] research.md ✅
- [x] data-model.md ✅
- [x] quickstart.md ✅
- [x] contracts/template-catalog-api.yaml ✅
- [x] contracts/deployment-management-api.yaml ✅
- [x] CLAUDE.md (agent context) ✅

---
*Based on Constitution v2.1.1 - See `/memory/constitution.md`*