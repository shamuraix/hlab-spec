"""
Configuration Parameter Model
Advanced type-safe parameter definitions with validation and transformation
"""
import re
import ipaddress
from enum import Enum
from typing import Dict, List, Optional, Any, Union, Callable, Type
from pydantic import BaseModel, Field, validator
from abc import ABC, abstractmethod


class ParameterType(str, Enum):
    """Extended parameter data types"""
    STRING = "string"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    # Extended types for infrastructure
    IP_ADDRESS = "ip_address"
    CIDR_BLOCK = "cidr_block"
    DOMAIN_NAME = "domain_name"
    PORT = "port"
    EMAIL = "email"
    URL = "url"
    JSON = "json"
    YAML = "yaml"


class ParameterValidator(ABC):
    """Abstract base class for parameter validators"""
    
    @abstractmethod
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        """Validate parameter value, return list of error messages"""
        pass


class StringValidator(ParameterValidator):
    """Validator for string parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, str):
            return ["Value must be a string"]
        
        errors = []
        
        if 'min_length' in constraints and len(value) < constraints['min_length']:
            errors.append(f"Must be at least {constraints['min_length']} characters long")
        
        if 'max_length' in constraints and len(value) > constraints['max_length']:
            errors.append(f"Must be at most {constraints['max_length']} characters long")
        
        if 'pattern' in constraints:
            pattern = constraints['pattern']
            if not re.match(pattern, value):
                errors.append(f"Must match pattern: {pattern}")
        
        if 'allowed_values' in constraints:
            allowed = constraints['allowed_values']
            if value not in allowed:
                errors.append(f"Must be one of: {', '.join(allowed)}")
        
        if 'forbidden_values' in constraints:
            forbidden = constraints['forbidden_values']
            if value in forbidden:
                errors.append(f"Cannot be one of: {', '.join(forbidden)}")
        
        return errors


class IntegerValidator(ParameterValidator):
    """Validator for integer parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, int):
            return ["Value must be an integer"]
        
        errors = []
        
        if 'min_value' in constraints and value < constraints['min_value']:
            errors.append(f"Must be at least {constraints['min_value']}")
        
        if 'max_value' in constraints and value > constraints['max_value']:
            errors.append(f"Must be at most {constraints['max_value']}")
        
        if 'multiple_of' in constraints and value % constraints['multiple_of'] != 0:
            errors.append(f"Must be multiple of {constraints['multiple_of']}")
        
        if 'even' in constraints and constraints['even'] and value % 2 != 0:
            errors.append("Must be an even number")
        
        if 'odd' in constraints and constraints['odd'] and value % 2 == 0:
            errors.append("Must be an odd number")
        
        return errors


class BooleanValidator(ParameterValidator):
    """Validator for boolean parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, bool):
            return ["Value must be a boolean (true/false)"]
        return []


class ArrayValidator(ParameterValidator):
    """Validator for array parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, list):
            return ["Value must be an array"]
        
        errors = []
        
        if 'min_items' in constraints and len(value) < constraints['min_items']:
            errors.append(f"Must have at least {constraints['min_items']} items")
        
        if 'max_items' in constraints and len(value) > constraints['max_items']:
            errors.append(f"Must have at most {constraints['max_items']} items")
        
        if 'unique_items' in constraints and constraints['unique_items']:
            if len(value) != len(set(str(item) for item in value)):
                errors.append("All items must be unique")
        
        if 'item_type' in constraints:
            item_type = constraints['item_type']
            type_validators = {
                'string': str,
                'integer': int,
                'boolean': bool,
                'object': dict
            }
            expected_type = type_validators.get(item_type)
            if expected_type:
                for i, item in enumerate(value):
                    if not isinstance(item, expected_type):
                        errors.append(f"Item {i} must be of type {item_type}")
        
        return errors


class IPAddressValidator(ParameterValidator):
    """Validator for IP address parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, str):
            return ["IP address must be a string"]
        
        try:
            ip = ipaddress.ip_address(value)
            
            errors = []
            
            if 'version' in constraints:
                required_version = constraints['version']
                if ip.version != required_version:
                    errors.append(f"Must be IPv{required_version} address")
            
            if 'private_only' in constraints and constraints['private_only']:
                if not ip.is_private:
                    errors.append("Must be a private IP address")
            
            if 'public_only' in constraints and constraints['public_only']:
                if ip.is_private:
                    errors.append("Must be a public IP address")
            
            return errors
            
        except ValueError:
            return ["Must be a valid IP address"]


class CIDRBlockValidator(ParameterValidator):
    """Validator for CIDR block parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, str):
            return ["CIDR block must be a string"]
        
        try:
            network = ipaddress.ip_network(value, strict=False)
            
            errors = []
            
            if 'min_prefix' in constraints:
                if network.prefixlen < constraints['min_prefix']:
                    errors.append(f"Network prefix must be at least /{constraints['min_prefix']}")
            
            if 'max_prefix' in constraints:
                if network.prefixlen > constraints['max_prefix']:
                    errors.append(f"Network prefix must be at most /{constraints['max_prefix']}")
            
            if 'private_only' in constraints and constraints['private_only']:
                if not network.is_private:
                    errors.append("Must be a private network")
            
            return errors
            
        except ValueError:
            return ["Must be a valid CIDR block (e.g., 192.168.1.0/24)"]


class DomainNameValidator(ParameterValidator):
    """Validator for domain name parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, str):
            return ["Domain name must be a string"]
        
        # Basic domain name validation
        domain_pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
        
        if not re.match(domain_pattern, value):
            return ["Must be a valid domain name"]
        
        errors = []
        
        if 'max_length' in constraints and len(value) > constraints['max_length']:
            errors.append(f"Domain name must be at most {constraints['max_length']} characters")
        
        if 'require_subdomain' in constraints and constraints['require_subdomain']:
            if '.' not in value:
                errors.append("Must include a subdomain")
        
        return errors


class PortValidator(ParameterValidator):
    """Validator for port number parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, int):
            return ["Port must be an integer"]
        
        if not (1 <= value <= 65535):
            return ["Port must be between 1 and 65535"]
        
        errors = []
        
        if 'well_known_only' in constraints and constraints['well_known_only']:
            if value > 1023:
                errors.append("Must be a well-known port (1-1023)")
        
        if 'unprivileged_only' in constraints and constraints['unprivileged_only']:
            if value <= 1023:
                errors.append("Must be an unprivileged port (>1023)")
        
        if 'forbidden_ports' in constraints:
            forbidden = constraints['forbidden_ports']
            if value in forbidden:
                errors.append(f"Port {value} is not allowed")
        
        return errors


class EmailValidator(ParameterValidator):
    """Validator for email parameters"""
    
    def validate(self, value: Any, constraints: Dict[str, Any]) -> List[str]:
        if not isinstance(value, str):
            return ["Email must be a string"]
        
        # Basic email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, value):
            return ["Must be a valid email address"]
        
        errors = []
        
        if 'allowed_domains' in constraints:
            domain = value.split('@')[1]
            if domain not in constraints['allowed_domains']:
                errors.append(f"Email domain must be one of: {', '.join(constraints['allowed_domains'])}")
        
        return errors


class ConfigurationParameterConstraints(BaseModel):
    """Enhanced parameter constraints with validation rules"""
    
    # String constraints
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None
    allowed_values: Optional[List[str]] = None
    forbidden_values: Optional[List[str]] = None
    
    # Integer constraints
    min_value: Optional[int] = None
    max_value: Optional[int] = None
    multiple_of: Optional[int] = None
    even: Optional[bool] = None
    odd: Optional[bool] = None
    
    # Array constraints
    min_items: Optional[int] = None
    max_items: Optional[int] = None
    unique_items: Optional[bool] = None
    item_type: Optional[str] = None
    
    # Network constraints
    version: Optional[int] = None  # IP version (4 or 6)
    private_only: Optional[bool] = None
    public_only: Optional[bool] = None
    min_prefix: Optional[int] = None
    max_prefix: Optional[int] = None
    
    # Domain constraints
    require_subdomain: Optional[bool] = None
    
    # Port constraints
    well_known_only: Optional[bool] = None
    unprivileged_only: Optional[bool] = None
    forbidden_ports: Optional[List[int]] = None
    
    # Email constraints
    allowed_domains: Optional[List[str]] = None


class EnhancedConfigurationParameter(BaseModel):
    """Enhanced configuration parameter with advanced validation"""
    
    name: str = Field(..., regex=r"^[a-z][a-z0-9_]*$", description="Parameter name in snake_case")
    type: ParameterType = Field(..., description="Parameter data type")
    description: str = Field(..., min_length=1, description="Parameter purpose and usage")
    required: bool = Field(default=False, description="Whether parameter is mandatory")
    default_value: Optional[Union[str, int, bool, List[Any], Dict[str, Any]]] = Field(
        default=None, description="Default value if not provided"
    )
    constraints: ConfigurationParameterConstraints = Field(
        default_factory=ConfigurationParameterConstraints, description="Validation constraints"
    )
    sensitive: bool = Field(default=False, description="Whether value contains secrets")
    category: str = Field(default="general", description="Parameter grouping")
    depends_on: List[str] = Field(default_factory=list, description="Other parameters this depends on")
    examples: List[str] = Field(default_factory=list, description="Example valid values")
    help_text: Optional[str] = Field(default=None, description="Additional help text")
    deprecated: bool = Field(default=False, description="Whether parameter is deprecated")
    deprecation_message: Optional[str] = Field(default=None, description="Deprecation warning message")

    class Config:
        use_enum_values = True

    @validator('constraints')
    def validate_constraints_for_type(cls, v, values):
        """Validate constraints are appropriate for parameter type"""
        param_type = values.get('type')
        if not param_type:
            return v

        # Convert to dict for validation
        constraints = v.dict(exclude_none=True) if isinstance(v, ConfigurationParameterConstraints) else v

        # Type-specific constraint validation
        type_constraint_map = {
            ParameterType.STRING: {
                'min_length', 'max_length', 'pattern', 'allowed_values', 'forbidden_values'
            },
            ParameterType.INTEGER: {
                'min_value', 'max_value', 'multiple_of', 'even', 'odd'
            },
            ParameterType.BOOLEAN: set(),
            ParameterType.ARRAY: {
                'min_items', 'max_items', 'unique_items', 'item_type'
            },
            ParameterType.OBJECT: set(),
            ParameterType.IP_ADDRESS: {
                'version', 'private_only', 'public_only'
            },
            ParameterType.CIDR_BLOCK: {
                'version', 'private_only', 'min_prefix', 'max_prefix'
            },
            ParameterType.DOMAIN_NAME: {
                'max_length', 'require_subdomain'
            },
            ParameterType.PORT: {
                'well_known_only', 'unprivileged_only', 'forbidden_ports'
            },
            ParameterType.EMAIL: {
                'allowed_domains'
            }
        }

        valid_constraints = type_constraint_map.get(param_type, set())
        invalid_constraints = set(constraints.keys()) - valid_constraints

        if invalid_constraints:
            raise ValueError(f"Invalid constraints for {param_type}: {invalid_constraints}")

        return v

    def get_validator(self) -> ParameterValidator:
        """Get appropriate validator for parameter type"""
        validators = {
            ParameterType.STRING: StringValidator(),
            ParameterType.INTEGER: IntegerValidator(),
            ParameterType.BOOLEAN: BooleanValidator(),
            ParameterType.ARRAY: ArrayValidator(),
            ParameterType.IP_ADDRESS: IPAddressValidator(),
            ParameterType.CIDR_BLOCK: CIDRBlockValidator(),
            ParameterType.DOMAIN_NAME: DomainNameValidator(),
            ParameterType.PORT: PortValidator(),
            ParameterType.EMAIL: EmailValidator()
        }
        
        return validators.get(self.type, StringValidator())

    def validate_value(self, value: Any) -> List[str]:
        """Validate parameter value against constraints"""
        if value is None:
            if self.required:
                return [f"Parameter '{self.name}' is required"]
            return []

        validator = self.get_validator()
        constraints = self.constraints.dict(exclude_none=True)
        
        errors = validator.validate(value, constraints)
        
        # Add parameter name to error messages
        return [f"Parameter '{self.name}': {error}" for error in errors]

    def get_constraint_description(self) -> str:
        """Get human-readable description of constraints"""
        constraints = self.constraints.dict(exclude_none=True)
        if not constraints:
            return "No additional constraints"

        descriptions = []
        
        # String constraints
        if 'min_length' in constraints:
            descriptions.append(f"minimum {constraints['min_length']} characters")
        if 'max_length' in constraints:
            descriptions.append(f"maximum {constraints['max_length']} characters")
        if 'pattern' in constraints:
            descriptions.append(f"must match pattern: {constraints['pattern']}")
        if 'allowed_values' in constraints:
            descriptions.append(f"allowed values: {', '.join(constraints['allowed_values'])}")
        
        # Integer constraints
        if 'min_value' in constraints:
            descriptions.append(f"minimum value: {constraints['min_value']}")
        if 'max_value' in constraints:
            descriptions.append(f"maximum value: {constraints['max_value']}")
        if 'odd' in constraints and constraints['odd']:
            descriptions.append("must be odd number")
        if 'even' in constraints and constraints['even']:
            descriptions.append("must be even number")
        
        # Network constraints
        if 'private_only' in constraints and constraints['private_only']:
            descriptions.append("must be private address")
        if 'version' in constraints:
            descriptions.append(f"must be IPv{constraints['version']}")
        
        return "; ".join(descriptions) if descriptions else "No additional constraints"

    def transform_value(self, value: Any) -> Any:
        """Transform value based on parameter type"""
        if value is None:
            return self.default_value

        # Type-specific transformations
        if self.type == ParameterType.PORT and isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                return value
        
        if self.type == ParameterType.BOOLEAN and isinstance(value, str):
            return value.lower() in ('true', 'yes', '1', 'on')
        
        if self.type in [ParameterType.ARRAY, ParameterType.OBJECT] and isinstance(value, str):
            try:
                import json
                return json.loads(value)
            except json.JSONDecodeError:
                return value

        return value