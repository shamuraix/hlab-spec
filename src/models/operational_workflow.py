"""
Operational Workflow Model
Day-2 operations management with execution tracking and validation
"""
import uuid
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator, root_validator
import json


class WorkflowType(str, Enum):
    """Available operational workflow types"""
    BACKUP = "backup"
    UPDATE = "update"
    SCALE = "scale"
    HEALTH_CHECK = "health_check"
    CLEANUP = "cleanup"
    ROLLBACK = "rollback"
    MIGRATE = "migrate"
    SECURITY_SCAN = "security_scan"


class WorkflowStatus(str, Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class WorkflowPriority(str, Enum):
    """Workflow execution priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class TriggerType(str, Enum):
    """Workflow trigger mechanisms"""
    MANUAL = "manual"
    SCHEDULED = "scheduled"
    EVENT_DRIVEN = "event_driven"
    THRESHOLD = "threshold"


class StepStatus(str, Enum):
    """Individual workflow step status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowStep(BaseModel):
    """Individual step within a workflow"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique step identifier")
    name: str = Field(..., min_length=1, description="Human-readable step name")
    description: str = Field(..., description="Step purpose and actions")
    command: str = Field(..., description="Command or script to execute")
    timeout_seconds: int = Field(default=300, ge=1, description="Step timeout in seconds")
    retry_count: int = Field(default=0, ge=0, le=5, description="Number of retries on failure")
    depends_on: List[str] = Field(default_factory=list, description="Step IDs this step depends on")
    continue_on_failure: bool = Field(default=False, description="Whether to continue workflow if step fails")
    
    # Execution tracking
    status: StepStatus = Field(default=StepStatus.PENDING, description="Current step status")
    started_at: Optional[datetime] = Field(default=None, description="Step start timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Step completion timestamp")
    output: Optional[str] = Field(default=None, description="Step execution output")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    exit_code: Optional[int] = Field(default=None, description="Command exit code")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @validator('command')
    def validate_command_safety(cls, v):
        """Basic command safety validation"""
        dangerous_commands = ['rm -rf /', 'dd if=', 'format', ':(){ :|:& };:']
        for dangerous in dangerous_commands:
            if dangerous in v.lower():
                raise ValueError(f"Command contains potentially dangerous pattern: {dangerous}")
        return v


class WorkflowSchedule(BaseModel):
    """Workflow scheduling configuration"""
    enabled: bool = Field(default=True, description="Whether scheduling is enabled")
    cron_expression: str = Field(..., description="Cron expression for scheduling")
    timezone: str = Field(default="UTC", description="Timezone for scheduling")
    max_concurrent_runs: int = Field(default=1, ge=1, le=10, description="Maximum concurrent executions")
    
    @validator('cron_expression')
    def validate_cron_expression(cls, v):
        """Basic cron expression validation"""
        parts = v.split()
        if len(parts) != 5:
            raise ValueError("Cron expression must have 5 parts (minute hour day month weekday)")
        return v


class WorkflowTrigger(BaseModel):
    """Workflow trigger configuration"""
    type: TriggerType = Field(..., description="Trigger mechanism type")
    configuration: Dict[str, Any] = Field(default_factory=dict, description="Trigger-specific configuration")
    
    @validator('configuration')
    def validate_trigger_configuration(cls, v, values):
        """Validate trigger configuration based on type"""
        trigger_type = values.get('type')
        
        if trigger_type == TriggerType.THRESHOLD:
            required_fields = {'metric', 'operator', 'value'}
            if not all(field in v for field in required_fields):
                raise ValueError(f"Threshold trigger requires: {required_fields}")
        
        elif trigger_type == TriggerType.EVENT_DRIVEN:
            if 'event_type' not in v:
                raise ValueError("Event-driven trigger requires 'event_type'")
        
        return v


class WorkflowExecution(BaseModel):
    """Single workflow execution instance"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique execution identifier")
    workflow_id: str = Field(..., description="Parent workflow identifier")
    trigger_type: TriggerType = Field(..., description="How execution was triggered")
    triggered_by: str = Field(..., description="User or system that triggered execution")
    
    # Execution state
    status: WorkflowStatus = Field(default=WorkflowStatus.PENDING, description="Execution status")
    started_at: Optional[datetime] = Field(default=None, description="Execution start timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Execution completion timestamp")
    
    # Results
    steps_completed: int = Field(default=0, ge=0, description="Number of completed steps")
    steps_failed: int = Field(default=0, ge=0, description="Number of failed steps")
    output_data: Dict[str, Any] = Field(default_factory=dict, description="Execution output data")
    error_summary: Optional[str] = Field(default=None, description="Error summary if failed")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    def get_duration(self) -> Optional[timedelta]:
        """Get execution duration"""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        elif self.started_at:
            return datetime.utcnow() - self.started_at
        return None

    def is_completed(self) -> bool:
        """Check if execution is in a terminal state"""
        return self.status in [WorkflowStatus.COMPLETED, WorkflowStatus.FAILED, 
                              WorkflowStatus.CANCELLED, WorkflowStatus.TIMEOUT]


class OperationalWorkflow(BaseModel):
    """
    Day-2 operations workflow definition with execution tracking
    """
    # Identity
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique workflow identifier")
    name: str = Field(..., min_length=1, max_length=100, description="Human-readable workflow name")
    description: str = Field(..., min_length=1, description="Workflow purpose and functionality")
    
    # Workflow definition
    type: WorkflowType = Field(..., description="Type of operational workflow")
    priority: WorkflowPriority = Field(default=WorkflowPriority.NORMAL, description="Execution priority")
    steps: List[WorkflowStep] = Field(..., min_items=1, description="Ordered workflow steps")
    
    # Configuration
    target_deployments: List[str] = Field(default_factory=list, description="Target deployment IDs")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Workflow parameters")
    environment_variables: Dict[str, str] = Field(default_factory=dict, description="Environment variables")
    
    # Scheduling and triggers
    schedule: Optional[WorkflowSchedule] = Field(default=None, description="Scheduling configuration")
    triggers: List[WorkflowTrigger] = Field(default_factory=list, description="Workflow triggers")
    
    # Execution settings
    timeout_minutes: int = Field(default=60, ge=1, le=1440, description="Overall workflow timeout")
    max_retries: int = Field(default=1, ge=0, le=5, description="Maximum execution retries")
    parallel_execution: bool = Field(default=False, description="Whether steps can run in parallel")
    
    # State tracking
    enabled: bool = Field(default=True, description="Whether workflow is enabled")
    executions: List[WorkflowExecution] = Field(default_factory=list, description="Execution history")
    
    # Metadata
    created_by: str = Field(..., description="User who created the workflow")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    tags: Dict[str, str] = Field(default_factory=dict, description="User-defined tags")

    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @validator('name')
    def validate_name_format(cls, v):
        """Validate workflow name follows naming conventions"""
        import re
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_\-\s]*$', v):
            raise ValueError("Workflow name must start with letter, contain only letters, numbers, underscores, hyphens, and spaces")
        return v

    @root_validator
    def validate_step_dependencies(cls, values):
        """Validate step dependencies form acyclic graph"""
        steps = values.get('steps', [])
        if not steps:
            return values

        # Build dependency graph
        step_ids = {step.id for step in steps}
        dependencies = {step.id: set(step.depends_on) for step in steps}

        # Check all dependencies exist
        for step_id, deps in dependencies.items():
            missing_deps = deps - step_ids
            if missing_deps:
                step_name = next(s.name for s in steps if s.id == step_id)
                raise ValueError(f"Step '{step_name}' depends on non-existent steps: {missing_deps}")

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
            raise ValueError("Step dependencies must not contain cycles")

        return values

    @root_validator
    def validate_workflow_type_requirements(cls, values):
        """Validate workflow meets type-specific requirements"""
        workflow_type = values.get('type')
        steps = values.get('steps', [])
        
        # Type-specific validation
        if workflow_type == WorkflowType.BACKUP:
            backup_commands = ['mysqldump', 'pg_dump', 'rsync', 'tar', 'restic']
            has_backup_step = any(
                any(cmd in step.command.lower() for cmd in backup_commands)
                for step in steps
            )
            if not has_backup_step:
                raise ValueError("Backup workflow must include at least one backup command")
        
        elif workflow_type == WorkflowType.HEALTH_CHECK:
            health_commands = ['curl', 'wget', 'nc', 'ping', 'systemctl status']
            has_health_step = any(
                any(cmd in step.command.lower() for cmd in health_commands)
                for step in steps
            )
            if not has_health_step:
                raise ValueError("Health check workflow must include at least one health verification command")

        return values

    def get_step_by_id(self, step_id: str) -> Optional[WorkflowStep]:
        """Get workflow step by ID"""
        for step in self.steps:
            if step.id == step_id:
                return step
        return None

    def get_ready_steps(self) -> List[WorkflowStep]:
        """Get steps that are ready to execute (dependencies met)"""
        completed_steps = {step.id for step in self.steps if step.status == StepStatus.COMPLETED}
        skipped_steps = {step.id for step in self.steps if step.status == StepStatus.SKIPPED}
        satisfied_dependencies = completed_steps.union(skipped_steps)
        
        ready_steps = []
        for step in self.steps:
            if (step.status == StepStatus.PENDING and 
                all(dep in satisfied_dependencies for dep in step.depends_on)):
                ready_steps.append(step)
        
        return ready_steps

    def get_failed_steps(self) -> List[WorkflowStep]:
        """Get all failed workflow steps"""
        return [step for step in self.steps if step.status == StepStatus.FAILED]

    def can_continue_after_failure(self) -> bool:
        """Check if workflow can continue after step failure"""
        failed_steps = self.get_failed_steps()
        return all(step.continue_on_failure for step in failed_steps)

    def start_execution(self, trigger_type: TriggerType, triggered_by: str) -> str:
        """Start new workflow execution"""
        execution = WorkflowExecution(
            workflow_id=self.id,
            trigger_type=trigger_type,
            triggered_by=triggered_by,
            status=WorkflowStatus.RUNNING,
            started_at=datetime.utcnow()
        )
        
        # Reset all step statuses
        for step in self.steps:
            step.status = StepStatus.PENDING
            step.started_at = None
            step.completed_at = None
            step.output = None
            step.error_message = None
            step.exit_code = None
        
        self.executions.append(execution)
        self.updated_at = datetime.utcnow()
        
        return execution.id

    def complete_execution(self, execution_id: str, status: WorkflowStatus, 
                          error_summary: Optional[str] = None):
        """Complete workflow execution"""
        for execution in self.executions:
            if execution.id == execution_id:
                execution.status = status
                execution.completed_at = datetime.utcnow()
                execution.error_summary = error_summary
                execution.steps_completed = len([s for s in self.steps if s.status == StepStatus.COMPLETED])
                execution.steps_failed = len([s for s in self.steps if s.status == StepStatus.FAILED])
                break
        
        self.updated_at = datetime.utcnow()

    def get_latest_execution(self) -> Optional[WorkflowExecution]:
        """Get most recent workflow execution"""
        if not self.executions:
            return None
        return max(self.executions, key=lambda x: x.started_at or datetime.min)

    def get_execution_statistics(self) -> Dict[str, Any]:
        """Get workflow execution statistics"""
        if not self.executions:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "average_duration_minutes": 0.0,
                "last_successful_execution": None
            }
        
        total = len(self.executions)
        successful = len([e for e in self.executions if e.status == WorkflowStatus.COMPLETED])
        
        # Calculate average duration for completed executions
        completed_executions = [e for e in self.executions if e.is_completed() and e.get_duration()]
        avg_duration = 0.0
        if completed_executions:
            total_seconds = sum(e.get_duration().total_seconds() for e in completed_executions)
            avg_duration = total_seconds / len(completed_executions) / 60  # Convert to minutes
        
        # Find last successful execution
        successful_executions = [e for e in self.executions if e.status == WorkflowStatus.COMPLETED]
        last_successful = None
        if successful_executions:
            last_successful = max(successful_executions, key=lambda x: x.completed_at).completed_at.isoformat()
        
        return {
            "total_executions": total,
            "success_rate": round((successful / total) * 100, 2),
            "average_duration_minutes": round(avg_duration, 2),
            "last_successful_execution": last_successful
        }

    def is_ready_to_execute(self) -> bool:
        """Check if workflow is ready for execution"""
        return (self.enabled and 
                len(self.steps) > 0 and
                not any(execution.status == WorkflowStatus.RUNNING for execution in self.executions))

    def get_workflow_summary(self) -> Dict[str, Any]:
        """Get workflow summary for list views"""
        latest_execution = self.get_latest_execution()
        stats = self.get_execution_statistics()
        
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "priority": self.priority,
            "enabled": self.enabled,
            "step_count": len(self.steps),
            "target_deployment_count": len(self.target_deployments),
            "has_schedule": self.schedule is not None and self.schedule.enabled,
            "trigger_count": len(self.triggers),
            "latest_execution_status": latest_execution.status if latest_execution else None,
            "success_rate": stats["success_rate"],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }