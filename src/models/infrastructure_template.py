"""
Infrastructure Template Model
Reusable configuration defining a complete infrastructure stack with inputs, outputs, and dependencies
"""
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator, root_validator
import re
from packaging import version


class TemplateCategory(str, Enum):
    """Template categories for classification"""
    MONITORING = "monitoring"
    STORAGE = "storage"
    NETWORKING = "networking"
    SECURITY = "security"
    CI_CD = "ci-cd"


class PlatformSupport(str, Enum):
    """Supported deployment platforms"""
    PROXMOX = "proxmox"
    K3S = "k3s"
    VM = "vm"
    BARE_METAL = "bare-metal"


class OSSupport(str, Enum):
    """Supported operating systems"""
    ROCKY_LINUX_9 = "rockylinux-9"
    UBUNTU_SERVER_24_04 = "ubuntu-server-24.04"
    DEBIAN_12 = "debian-12"


class HardeningProfile(str, Enum):
    """Available security hardening options"""
    CIS_LEVEL1 = "cis-level1"
    CUSTOM = "custom"


class ParameterType(str, Enum):
    """Supported parameter data types"""
    STRING = "string"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


class ConfigurationParameter(BaseModel):
    """Template parameter definition with validation constraints"""
    name: str = Field(..., regex=r"^[a-z][a-z0-9_]*$", description="Parameter name in snake_case")
    type: ParameterType = Field(..., description="Parameter data type")
    description: str = Field(..., min_length=1, description="Parameter purpose and usage")
    required: bool = Field(default=False, description="Whether parameter is mandatory")
    default_value: Optional[Union[str, int, bool, List[Any], Dict[str, Any]]] = Field(
        default=None, description="Default value if not provided"
    )
    constraints: Dict[str, Any] = Field(default_factory=dict, description="Validation rules and limits")
    sensitive: bool = Field(default=False, description="Whether value contains secrets")
    category: str = Field(default="general", description="Parameter grouping")
    depends_on: List[str] = Field(default_factory=list, description="Other parameters this depends on")
    examples: List[str] = Field(default_factory=list, description="Example valid values")

    @validator('constraints')
    def validate_constraints(cls, v, values):
        """Validate constraints match parameter type"""
        param_type = values.get('type')
        if not param_type:
            return v

        # Type-specific constraint validation
        if param_type == ParameterType.STRING:
            valid_constraints = {'min_length', 'max_length', 'pattern', 'allowed_values'}
        elif param_type == ParameterType.INTEGER:
            valid_constraints = {'min_value', 'max_value', 'multiple_of'}
        elif param_type == ParameterType.ARRAY:
            valid_constraints = {'min_items', 'max_items', 'unique_items', 'item_type'}
        elif param_type == ParameterType.OBJECT:
            valid_constraints = {'required_properties', 'additional_properties'}
        else:
            valid_constraints = set()

        # Check for invalid constraint keys
        invalid_constraints = set(v.keys()) - valid_constraints
        if invalid_constraints:
            raise ValueError(f"Invalid constraints for {param_type}: {invalid_constraints}")

        return v

    @validator('default_value')
    def validate_default_type(cls, v, values):
        """Validate default value matches parameter type"""
        if v is None:
            return v

        param_type = values.get('type')
        if not param_type:
            return v

        type_validators = {
            ParameterType.STRING: str,
            ParameterType.INTEGER: int,
            ParameterType.BOOLEAN: bool,
            ParameterType.ARRAY: list,
            ParameterType.OBJECT: dict
        }

        expected_type = type_validators.get(param_type)
        if expected_type and not isinstance(v, expected_type):
            raise ValueError(f"Default value must be of type {expected_type.__name__}")

        return v


class TemplateDependency(BaseModel):
    """Template dependency specification"""
    template_id: str = Field(..., description="Required template identifier")
    version_constraint: str = Field(default=">=1.0.0", description="Version constraint (semver)")
    optional: bool = Field(default=False, description="Whether dependency is optional")

    @validator('version_constraint')
    def validate_version_constraint(cls, v):
        """Validate version constraint format"""
        # Basic semver constraint validation
        constraint_pattern = r'^(>=|>|<=|<|==|!=)?\d+\.\d+\.\d+$'
        if not re.match(constraint_pattern, v):
            raise ValueError("Version constraint must follow semver format with optional operator")
        return v


class TemplateOutput(BaseModel):
    """Template output definition"""
    name: str = Field(..., regex=r"^[a-z][a-z0-9_]*$", description="Output name")
    description: str = Field(..., description="Output purpose")
    type: str = Field(..., description="Output data type")
    sensitive: bool = Field(default=False, description="Whether output contains sensitive data")


class ResourceRequirements(BaseModel):
    """Infrastructure resource requirements"""
    cpu_cores: float = Field(gt=0, description="Required CPU cores")
    memory_gb: float = Field(gt=0, description="Required memory in GB")
    storage_gb: float = Field(gt=0, description="Required storage in GB")
    network_ports: List[int] = Field(default_factory=list, description="Required network ports")

    @validator('network_ports')
    def validate_ports(cls, v):
        """Validate port numbers are in valid range"""
        for port in v:
            if not (1 <= port <= 65535):
                raise ValueError(f"Port {port} must be between 1 and 65535")
        return v


class TemplateMetadata(BaseModel):
    """Template metadata and documentation"""
    author: str = Field(..., description="Template author")
    tags: List[str] = Field(default_factory=list, description="Classification tags")
    documentation_url: Optional[str] = Field(default=None, description="Documentation link")
    repository_url: Optional[str] = Field(default=None, description="Source repository")
    license: str = Field(default="MIT", description="Template license")


class InfrastructureTemplate(BaseModel):
    """
    Reusable configuration defining a complete infrastructure stack
    with inputs, outputs, and dependencies
    """
    id: str = Field(..., regex=r"^[a-z][a-z0-9-]*-v\d+\.\d+\.\d+$", description="Unique template identifier")
    name: str = Field(..., min_length=1, max_length=100, description="Human-readable name")
    version: str = Field(..., description="Semantic version (MAJOR.MINOR.PATCH)")
    description: str = Field(..., min_length=1, description="Purpose and capabilities description")
    category: TemplateCategory = Field(..., description="Template category")
    platform_support: List[PlatformSupport] = Field(..., description="Supported platforms")
    os_support: List[OSSupport] = Field(..., description="Supported operating systems")
    hardening_profiles: List[HardeningProfile] = Field(..., description="Available hardening options")
    
    # Template configuration
    parameters: List[ConfigurationParameter] = Field(default_factory=list, description="Configurable parameters")
    dependencies: List[TemplateDependency] = Field(default_factory=list, description="Template dependencies")
    outputs: List[TemplateOutput] = Field(default_factory=list, description="Template outputs")
    
    # Resource and metadata
    resources: ResourceRequirements = Field(..., description="Resource requirements")
    metadata: TemplateMetadata = Field(..., description="Template metadata")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @validator('version')
    def validate_semantic_version(cls, v):
        """Validate version follows semantic versioning"""
        try:
            version.Version(v)
        except version.InvalidVersion:
            raise ValueError("Version must follow semantic versioning format (MAJOR.MINOR.PATCH)")
        return v

    @validator('id')
    def validate_id_version_consistency(cls, v, values):
        """Validate ID contains correct version"""
        template_version = values.get('version')
        if template_version and not v.endswith(f"-v{template_version}"):
            raise ValueError(f"Template ID must end with -v{template_version}")
        return v

    @root_validator
    def validate_parameter_dependencies(cls, values):
        """Validate parameter dependencies form acyclic graph"""
        parameters = values.get('parameters', [])
        if not parameters:
            return values

        # Build dependency graph
        param_names = {p.name for p in parameters}
        dependencies = {p.name: set(p.depends_on) for p in parameters}

        # Check all dependencies exist
        for param_name, deps in dependencies.items():
            missing_deps = deps - param_names
            if missing_deps:
                raise ValueError(f"Parameter {param_name} depends on non-existent parameters: {missing_deps}")

        # Check for cycles using DFS
        def has_cycle(graph):
            white = set(graph.keys())
            gray = set()
            black = set()

            def visit(node):
                if node in black:
                    return False
                if node in gray:
                    return True  # Cycle detected

                gray.add(node)
                white.discard(node)

                for neighbor in graph.get(node, set()):
                    if visit(neighbor):
                        return True

                gray.discard(node)
                black.add(node)
                return False

            return any(visit(node) for node in white)

        if has_cycle(dependencies):
            raise ValueError("Parameter dependencies must not contain cycles")

        return values

    @root_validator
    def validate_required_parameters(cls, values):
        """Validate template has required parameters for its category"""
        category = values.get('category')
        parameters = values.get('parameters', [])
        param_names = {p.name for p in parameters}

        # Category-specific required parameters
        required_by_category = {
            TemplateCategory.MONITORING: {'domain', 'k3s_masters'},
            TemplateCategory.STORAGE: {'storage_size'},
            TemplateCategory.NETWORKING: {'network_subnet'},
            TemplateCategory.SECURITY: {'hardening_profile'},
            TemplateCategory.CI_CD: {'domain', 'admin_email'}
        }

        required_params = required_by_category.get(category, set())
        missing_params = required_params - param_names

        if missing_params:
            raise ValueError(f"Template category {category} requires parameters: {missing_params}")

        return values

    def validate_configuration(self, configuration: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Validate user configuration against template parameters
        Returns dict with 'errors' and 'warnings' lists
        """
        errors = []
        warnings = []

        # Get parameter definitions by name
        params_by_name = {p.name: p for p in self.parameters}

        # Check required parameters
        for param in self.parameters:
            if param.required and param.name not in configuration:
                errors.append(f"Required parameter '{param.name}' is missing")

        # Validate provided parameters
        for param_name, value in configuration.items():
            if param_name not in params_by_name:
                warnings.append(f"Unknown parameter '{param_name}' will be ignored")
                continue

            param = params_by_name[param_name]
            param_errors = self._validate_parameter_value(param, value)
            errors.extend(param_errors)

        return {"errors": errors, "warnings": warnings}

    def _validate_parameter_value(self, param: ConfigurationParameter, value: Any) -> List[str]:
        """Validate single parameter value against its definition"""
        errors = []

        # Type validation
        type_validators = {
            ParameterType.STRING: str,
            ParameterType.INTEGER: int,
            ParameterType.BOOLEAN: bool,
            ParameterType.ARRAY: list,
            ParameterType.OBJECT: dict
        }

        expected_type = type_validators.get(param.type)
        if expected_type and not isinstance(value, expected_type):
            errors.append(f"Parameter '{param.name}' must be of type {expected_type.__name__}")
            return errors

        # Constraint validation
        constraints = param.constraints
        
        if param.type == ParameterType.STRING:
            if 'min_length' in constraints and len(value) < constraints['min_length']:
                errors.append(f"Parameter '{param.name}' must be at least {constraints['min_length']} characters")
            if 'max_length' in constraints and len(value) > constraints['max_length']:
                errors.append(f"Parameter '{param.name}' must be at most {constraints['max_length']} characters")
            if 'pattern' in constraints and not re.match(constraints['pattern'], value):
                errors.append(f"Parameter '{param.name}' does not match required pattern")
            if 'allowed_values' in constraints and value not in constraints['allowed_values']:
                errors.append(f"Parameter '{param.name}' must be one of: {constraints['allowed_values']}")

        elif param.type == ParameterType.INTEGER:
            if 'min_value' in constraints and value < constraints['min_value']:
                errors.append(f"Parameter '{param.name}' must be at least {constraints['min_value']}")
            if 'max_value' in constraints and value > constraints['max_value']:
                errors.append(f"Parameter '{param.name}' must be at most {constraints['max_value']}")
            if 'multiple_of' in constraints and value % constraints['multiple_of'] != 0:
                errors.append(f"Parameter '{param.name}' must be multiple of {constraints['multiple_of']}")

        elif param.type == ParameterType.ARRAY:
            if 'min_items' in constraints and len(value) < constraints['min_items']:
                errors.append(f"Parameter '{param.name}' must have at least {constraints['min_items']} items")
            if 'max_items' in constraints and len(value) > constraints['max_items']:
                errors.append(f"Parameter '{param.name}' must have at most {constraints['max_items']} items")
            if 'unique_items' in constraints and constraints['unique_items'] and len(value) != len(set(value)):
                errors.append(f"Parameter '{param.name}' must have unique items")

        return errors

    def get_parameter(self, name: str) -> Optional[ConfigurationParameter]:
        """Get parameter definition by name"""
        for param in self.parameters:
            if param.name == name:
                return param
        return None

    def get_required_parameters(self) -> List[ConfigurationParameter]:
        """Get list of required parameters"""
        return [p for p in self.parameters if p.required]

    def get_parameters_by_category(self, category: str) -> List[ConfigurationParameter]:
        """Get parameters filtered by category"""
        return [p for p in self.parameters if p.category == category]

    def supports_os(self, os: str) -> bool:
        """Check if template supports given operating system"""
        return os in [os.value for os in self.os_support]

    def supports_platform(self, platform: str) -> bool:
        """Check if template supports given platform"""
        return platform in [p.value for p in self.platform_support]

    def supports_hardening(self, profile: str) -> bool:
        """Check if template supports given hardening profile"""
        return profile in [h.value for h in self.hardening_profiles]