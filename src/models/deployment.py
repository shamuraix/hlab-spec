"""
Deployment Model
An instantiated template with user-specific configurations and current state
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator, root_validator
import json


class DeploymentEnvironment(str, Enum):
    """Target deployment environments"""
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"


class DeploymentState(str, Enum):
    """Deployment lifecycle states"""
    PENDING = "pending"
    DEPLOYING = "deploying"
    DEPLOYED = "deployed"
    FAILED = "failed"
    UPDATING = "updating"
    DESTROYING = "destroying"
    DESTROYED = "destroyed"


class HealthStatus(str, Enum):
    """Deployment health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class EndpointType(str, Enum):
    """Service endpoint types"""
    HTTP = "http"
    HTTPS = "https"
    TCP = "tcp"
    UDP = "udp"


class ServiceEndpoint(BaseModel):
    """Service endpoint configuration"""
    name: str = Field(..., description="Endpoint name")
    type: EndpointType = Field(..., description="Endpoint protocol type")
    url: str = Field(..., description="Endpoint URL")
    port: int = Field(..., ge=1, le=65535, description="Port number")
    path: Optional[str] = Field(default="/", description="URL path")
    description: Optional[str] = Field(default=None, description="Endpoint description")
    internal_only: bool = Field(default=False, description="Whether endpoint is internal only")

    class Config:
        use_enum_values = True

    @validator('url')
    def validate_url_format(cls, v, values):
        """Validate URL format"""
        endpoint_type = values.get('type')
        if endpoint_type in [EndpointType.HTTP, EndpointType.HTTPS]:
            if not (v.startswith('http://') or v.startswith('https://')):
                raise ValueError("HTTP/HTTPS endpoints must start with http:// or https://")
        return v


class ResourceUsage(BaseModel):
    """Current resource usage metrics"""
    cpu_cores_used: float = Field(ge=0, description="CPU cores currently used")
    memory_gb_used: float = Field(ge=0, description="Memory in GB currently used")
    storage_gb_used: float = Field(ge=0, description="Storage in GB currently used")
    network_ingress_mbps: float = Field(ge=0, default=0, description="Network ingress in Mbps")
    network_egress_mbps: float = Field(ge=0, default=0, description="Network egress in Mbps")
    last_updated: datetime = Field(default_factory=datetime.utcnow, description="Last metrics update")

    class Config:
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }


class LogLevel(str, Enum):
    """Log severity levels"""
    DEBUG = "debug"
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


class DeploymentLog(BaseModel):
    """Deployment log entry"""
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Log timestamp")
    level: LogLevel = Field(..., description="Log level")
    component: str = Field(..., description="Component that generated the log")
    message: str = Field(..., description="Log message")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional log details")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }


class InfrastructureState(BaseModel):
    """OpenTofu/Terraform state information"""
    state_version: int = Field(default=1, description="State format version")
    state_file_path: Optional[str] = Field(default=None, description="Path to state file")
    state_backend: Optional[str] = Field(default=None, description="State backend type")
    resources_count: int = Field(ge=0, default=0, description="Number of managed resources")
    last_applied: Optional[datetime] = Field(default=None, description="Last successful apply")
    state_hash: Optional[str] = Field(default=None, description="State content hash for integrity")

    class Config:
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }


class Deployment(BaseModel):
    """
    An instantiated template with user-specific configurations and current state
    """
    # Identity
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique deployment identifier")
    name: str = Field(..., min_length=1, max_length=100, description="User-defined deployment name")
    
    # Template reference
    template_id: str = Field(..., description="Reference to Infrastructure Template")
    template_version: str = Field(..., description="Specific template version used")
    
    # Deployment configuration
    environment: DeploymentEnvironment = Field(..., description="Target environment")
    configuration: Dict[str, Any] = Field(default_factory=dict, description="User-provided parameter values")
    
    # State management
    state: DeploymentState = Field(default=DeploymentState.PENDING, description="Current deployment state")
    health_status: HealthStatus = Field(default=HealthStatus.UNKNOWN, description="Current health status")
    
    # Timestamps and tracking
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Deployment creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last modification timestamp")
    deployed_by: str = Field(..., description="User who initiated deployment")
    
    # Infrastructure details
    infrastructure_state: Optional[InfrastructureState] = Field(
        default=None, description="OpenTofu state information"
    )
    endpoints: List[ServiceEndpoint] = Field(default_factory=list, description="Service endpoints")
    resource_usage: Optional[ResourceUsage] = Field(default=None, description="Current resource usage")
    
    # Operational data
    logs: List[DeploymentLog] = Field(default_factory=list, description="Deployment logs")
    tags: Dict[str, str] = Field(default_factory=dict, description="User-defined tags")
    
    # Metadata
    retry_count: int = Field(ge=0, default=0, description="Number of deployment retries")
    rollback_version: Optional[str] = Field(default=None, description="Version to rollback to if needed")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @validator('name')
    def validate_name_format(cls, v):
        """Validate deployment name follows naming conventions"""
        import re
        if not re.match(r'^[a-z][a-z0-9-]*[a-z0-9]$', v):
            raise ValueError("Deployment name must start with letter, contain only lowercase letters, numbers, and hyphens")
        return v

    @validator('template_version')
    def validate_template_version_format(cls, v):
        """Validate template version follows semantic versioning"""
        import re
        if not re.match(r'^\d+\.\d+\.\d+$', v):
            raise ValueError("Template version must follow semantic versioning (MAJOR.MINOR.PATCH)")
        return v

    @root_validator
    def validate_state_transitions(cls, values):
        """Validate deployment state transitions are valid"""
        state = values.get('state')
        created_at = values.get('created_at')
        updated_at = values.get('updated_at')

        # Valid state transitions
        valid_transitions = {
            DeploymentState.PENDING: [DeploymentState.DEPLOYING, DeploymentState.DESTROYING],
            DeploymentState.DEPLOYING: [DeploymentState.DEPLOYED, DeploymentState.FAILED],
            DeploymentState.DEPLOYED: [DeploymentState.UPDATING, DeploymentState.DESTROYING],
            DeploymentState.FAILED: [DeploymentState.PENDING, DeploymentState.DESTROYING],
            DeploymentState.UPDATING: [DeploymentState.DEPLOYED, DeploymentState.FAILED],
            DeploymentState.DESTROYING: [DeploymentState.DESTROYED],
            DeploymentState.DESTROYED: []  # Terminal state
        }

        # Store valid transitions for runtime validation
        values['_valid_next_states'] = valid_transitions.get(state, [])
        
        return values

    @root_validator
    def update_timestamp_on_state_change(cls, values):
        """Update timestamp when state changes"""
        # This would be handled by the service layer in practice
        # but we include it here for model completeness
        if 'state' in values:
            values['updated_at'] = datetime.utcnow()
        return values

    def can_transition_to(self, new_state: DeploymentState) -> bool:
        """Check if deployment can transition to new state"""
        valid_next_states = getattr(self, '_valid_next_states', [])
        return new_state in valid_next_states

    def add_log_entry(self, level: LogLevel, component: str, message: str, details: Optional[Dict[str, Any]] = None):
        """Add a log entry to the deployment"""
        log_entry = DeploymentLog(
            level=level,
            component=component,
            message=message,
            details=details or {}
        )
        self.logs.append(log_entry)
        self.updated_at = datetime.utcnow()

    def update_resource_usage(self, cpu_cores: float, memory_gb: float, storage_gb: float,
                            network_ingress_mbps: float = 0, network_egress_mbps: float = 0):
        """Update resource usage metrics"""
        self.resource_usage = ResourceUsage(
            cpu_cores_used=cpu_cores,
            memory_gb_used=memory_gb,
            storage_gb_used=storage_gb,
            network_ingress_mbps=network_ingress_mbps,
            network_egress_mbps=network_egress_mbps
        )
        self.updated_at = datetime.utcnow()

    def add_endpoint(self, name: str, endpoint_type: EndpointType, url: str, port: int,
                    path: str = "/", description: Optional[str] = None, internal_only: bool = False):
        """Add a service endpoint"""
        endpoint = ServiceEndpoint(
            name=name,
            type=endpoint_type,
            url=url,
            port=port,
            path=path,
            description=description,
            internal_only=internal_only
        )
        self.endpoints.append(endpoint)
        self.updated_at = datetime.utcnow()

    def get_endpoint(self, name: str) -> Optional[ServiceEndpoint]:
        """Get endpoint by name"""
        for endpoint in self.endpoints:
            if endpoint.name == name:
                return endpoint
        return None

    def get_public_endpoints(self) -> List[ServiceEndpoint]:
        """Get only public (non-internal) endpoints"""
        return [ep for ep in self.endpoints if not ep.internal_only]

    def update_state(self, new_state: DeploymentState, message: Optional[str] = None):
        """Update deployment state with validation"""
        if not self.can_transition_to(new_state):
            current_valid = getattr(self, '_valid_next_states', [])
            raise ValueError(f"Cannot transition from {self.state} to {new_state}. Valid transitions: {current_valid}")
        
        old_state = self.state
        self.state = new_state
        self.updated_at = datetime.utcnow()
        
        # Add log entry for state change
        log_message = message or f"State changed from {old_state} to {new_state}"
        self.add_log_entry(LogLevel.INFO, "deployment-manager", log_message)
        
        # Update health status based on state
        if new_state == DeploymentState.DEPLOYED:
            self.health_status = HealthStatus.HEALTHY
        elif new_state in [DeploymentState.FAILED, DeploymentState.DESTROYING]:
            self.health_status = HealthStatus.UNHEALTHY
        elif new_state in [DeploymentState.DEPLOYING, DeploymentState.UPDATING]:
            self.health_status = HealthStatus.UNKNOWN

    def update_infrastructure_state(self, resources_count: int, state_hash: Optional[str] = None,
                                  state_file_path: Optional[str] = None, backend: Optional[str] = None):
        """Update infrastructure state information"""
        if not self.infrastructure_state:
            self.infrastructure_state = InfrastructureState()
        
        self.infrastructure_state.resources_count = resources_count
        self.infrastructure_state.state_hash = state_hash
        self.infrastructure_state.state_file_path = state_file_path
        self.infrastructure_state.state_backend = backend
        self.infrastructure_state.last_applied = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def get_recent_logs(self, count: int = 100, level: Optional[LogLevel] = None) -> List[DeploymentLog]:
        """Get recent log entries, optionally filtered by level"""
        logs = self.logs
        if level:
            logs = [log for log in logs if log.level == level]
        
        # Sort by timestamp (most recent first) and limit count
        sorted_logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)
        return sorted_logs[:count]

    def get_error_logs(self) -> List[DeploymentLog]:
        """Get all error-level log entries"""
        return [log for log in self.logs if log.level == LogLevel.ERROR]

    def is_healthy(self) -> bool:
        """Check if deployment is in healthy state"""
        return (self.state == DeploymentState.DEPLOYED and 
                self.health_status == HealthStatus.HEALTHY)

    def is_terminal_state(self) -> bool:
        """Check if deployment is in a terminal state"""
        return self.state in [DeploymentState.DESTROYED, DeploymentState.FAILED]

    def can_be_updated(self) -> bool:
        """Check if deployment can be updated"""
        return self.state == DeploymentState.DEPLOYED

    def can_be_destroyed(self) -> bool:
        """Check if deployment can be destroyed"""
        return self.state in [DeploymentState.DEPLOYED, DeploymentState.FAILED, DeploymentState.PENDING]

    def get_deployment_summary(self) -> Dict[str, Any]:
        """Get deployment summary for list views"""
        return {
            "id": self.id,
            "name": self.name,
            "template_id": self.template_id,
            "template_version": self.template_version,
            "environment": self.environment,
            "state": self.state,
            "health_status": self.health_status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "deployed_by": self.deployed_by,
            "endpoint_count": len(self.endpoints),
            "public_endpoint_count": len(self.get_public_endpoints())
        }

    def to_export_format(self) -> Dict[str, Any]:
        """Export deployment configuration for backup/migration"""
        return {
            "name": self.name,
            "template_id": self.template_id,
            "template_version": self.template_version,
            "environment": self.environment,
            "configuration": self.configuration,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "deployed_by": self.deployed_by
        }