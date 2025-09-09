# Data Model: Homelab Infrastructure as Code Platform

**Status**: Design Complete  
**Date**: 2025-09-09

## Overview
Data model for the homelab IaC platform defining entities, relationships, and validation rules derived from functional requirements and user scenarios.

---

## Core Entities

### Infrastructure Template
**Purpose**: Reusable configuration defining a complete infrastructure stack with inputs, outputs, and dependencies

**Attributes**:
- `id`: Unique identifier (e.g., "monitoring-stack-v1.2.0")
- `name`: Human-readable name (e.g., "Prometheus Monitoring Stack")
- `version`: Semantic version (MAJOR.MINOR.PATCH)
- `description`: Purpose and capabilities description
- `category`: Template category (monitoring, storage, networking, security, ci-cd)
- `platform_support`: Supported platforms (proxmox, k3s, vm, bare-metal)
- `os_support`: Supported operating systems (rockylinux-9, ubuntu-server-24.04, debian-12)
- `hardening_profiles`: Available security hardening options (cis-level1, custom)
- `parameters`: Map of configurable parameters with types and constraints
- `dependencies`: List of required template dependencies
- `outputs`: Exported values for other templates
- `resources`: Resource requirements (CPU, memory, storage)
- `metadata`: Creation date, author, tags, documentation links

**Validation Rules**:
- Version must follow semantic versioning format
- All parameters must have type definitions and constraints
- Dependencies must reference existing template versions
- Resource requirements must be quantified

**Relationships**:
- Has many Configuration Parameters
- Has many Template Dependencies  
- Can be instantiated as multiple Deployments

---

### Deployment
**Purpose**: An instantiated template with user-specific configurations and current state

**Attributes**:
- `id`: Unique deployment identifier (UUID)
- `name`: User-defined deployment name
- `template_id`: Reference to Infrastructure Template
- `template_version`: Specific template version used
- `environment`: Target environment (dev, staging, prod)
- `configuration`: User-provided parameter values
- `state`: Current deployment state (pending, deploying, deployed, failed, updating, destroying)
- `created_at`: Deployment creation timestamp
- `updated_at`: Last modification timestamp
- `deployed_by`: User who initiated deployment
- `infrastructure_state`: OpenTofu state information
- `health_status`: Current health check status
- `endpoints`: Service endpoints and access information

**Validation Rules**:
- Configuration must satisfy all template parameter constraints
- Template version must exist and be compatible
- State transitions must follow defined workflow
- Health checks must be configured for critical services

**State Transitions**:
- `pending` → `deploying` → `deployed` OR `failed`
- `deployed` → `updating` → `deployed` OR `failed`
- `deployed` → `destroying` → `destroyed`
- `failed` → `pending` (retry) OR `destroying` (cleanup)

**Relationships**:
- Belongs to one Infrastructure Template
- Has many Operational Workflows
- Has many Configuration Overrides
- Has one Infrastructure State

---

### Configuration Parameter
**Purpose**: User-customizable input that modifies template behavior while maintaining security constraints

**Attributes**:
- `name`: Parameter name (snake_case)
- `type`: Data type (string, integer, boolean, array, object)
- `description`: Parameter purpose and usage
- `default_value`: Default value if not provided
- `required`: Whether parameter is mandatory
- `constraints`: Validation rules and limits
- `sensitive`: Whether value contains secrets
- `category`: Parameter grouping (networking, security, resources, features)
- `depends_on`: Other parameters this depends on
- `examples`: Example valid values

**Validation Rules**:
- Type must be one of supported types
- Constraints must be valid for the specified type
- Sensitive parameters must not have default values in logs
- Dependencies must form acyclic graph

**Constraint Types**:
- String: min_length, max_length, pattern, allowed_values
- Integer: min_value, max_value, multiple_of
- Array: min_items, max_items, unique_items
- Object: required_properties, additional_properties

**Relationships**:
- Belongs to one Infrastructure Template
- Can reference other Configuration Parameters

---

### Operational Workflow
**Purpose**: Automated process for day-2 operations like updates, backups, and scaling

**Attributes**:
- `id`: Workflow unique identifier
- `name`: Workflow name (e.g., "Weekly Security Updates")
- `type`: Workflow category (backup, update, scale, health_check, cleanup)
- `deployment_id`: Target deployment reference
- `schedule`: Cron expression for automated execution
- `enabled`: Whether workflow is active
- `configuration`: Workflow-specific parameters
- `last_run`: Last execution timestamp
- `next_run`: Next scheduled execution
- `success_rate`: Historical success percentage
- `retry_policy`: Failure retry configuration
- `notifications`: Alert configuration for workflow events

**Validation Rules**:
- Schedule must be valid cron expression
- Retry policy must specify limits and backoff strategy
- Notification channels must be configured
- Workflow type must match deployment capabilities

**Workflow Types**:
- `backup`: Data and configuration backups
- `update`: Software and security updates  
- `scale`: Resource scaling operations
- `health_check`: Service health monitoring
- `cleanup`: Resource cleanup and optimization

**Relationships**:
- Belongs to one Deployment
- Has many Workflow Executions
- Has many Notification Rules

---

### Template Catalog
**Purpose**: Central repository of available templates with metadata, documentation, and version history

**Attributes**:
- `templates`: Map of template ID to template metadata
- `categories`: Available template categories with descriptions
- `tags`: Common tags for template classification
- `search_index`: Searchable metadata for template discovery
- `featured`: Highlighted templates for common use cases
- `compatibility_matrix`: Platform and version compatibility information
- `update_policy`: Automatic update preferences
- `last_updated`: Catalog refresh timestamp

**Validation Rules**:
- All referenced templates must exist
- Categories must be predefined
- Compatibility matrix must be accurate
- Featured templates must be stable versions

**Search Capabilities**:
- Text search across name, description, tags
- Filter by category, platform support, resource requirements
- Sort by popularity, creation date, update frequency
- Dependency visualization and impact analysis

**Relationships**:
- Contains many Infrastructure Templates
- Tracks Template Version History
- Manages Template Dependencies

---

## Entity Relationships

```
Template Catalog
├── Infrastructure Template (1:many)
│   ├── Configuration Parameter (1:many)
│   ├── Template Dependencies (many:many)
│   └── Deployment (1:many)
│       ├── Configuration Override (1:many)
│       ├── Infrastructure State (1:1)
│       ├── Operational Workflow (1:many)
│       │   ├── Workflow Execution (1:many)
│       │   └── Notification Rule (1:many)
│       └── Health Check (1:many)
└── Version History (1:many)
```

---

## Data Flow Patterns

### Template Discovery Flow
1. User searches Template Catalog
2. Filter/sort templates by criteria
3. View template details and dependencies
4. Validate resource requirements
5. Select template for deployment

### Deployment Flow  
1. Select Infrastructure Template
2. Configure required parameters
3. Validate configuration against constraints
4. Create Deployment record with pending state
5. Execute infrastructure provisioning
6. Update deployment state based on results
7. Configure operational workflows
8. Enable health monitoring

### Day-2 Operations Flow
1. Operational Workflow triggers (schedule/event)
2. Execute workflow against target Deployment
3. Update Infrastructure State if needed
4. Log execution results and metrics
5. Send notifications based on outcome
6. Schedule next execution if recurring

---

## Security Considerations

### Sensitive Data Handling
- All sensitive parameters encrypted at rest
- No sensitive data in logs or audit trails
- Access control based on deployment ownership
- Secret rotation integrated with OpenBAO

### State Management
- Infrastructure state stored securely with encryption
- State locking prevents concurrent modifications  
- Backup and recovery procedures for state data
- Audit trail for all state modifications

### Access Control
- Role-based access to deployments and templates
- Environment-based access restrictions
- API authentication and authorization
- Audit logging for all administrative actions

---

## Data Validation Schema

All entities must validate against JSON Schema definitions:
- Required fields must be present
- Data types must match specifications
- Constraints must be satisfied
- Relationships must be valid
- Business rules must be enforced

Schema files will be generated in the contracts/ directory during Phase 1 implementation.