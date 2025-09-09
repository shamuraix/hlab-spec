"""
Template Catalog Model
Centralized registry for discovering and managing infrastructure templates
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set, Union
from pydantic import BaseModel, Field, validator, root_validator
import re
from packaging import version


class CatalogSource(str, Enum):
    """Template catalog source types"""
    LOCAL = "local"
    GIT_REPOSITORY = "git_repository"
    HTTP_REGISTRY = "http_registry"
    ARTIFACTORY = "artifactory"


class TemplateStatus(str, Enum):
    """Template lifecycle status"""
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"
    BETA = "beta"
    EXPERIMENTAL = "experimental"


class CompatibilityLevel(str, Enum):
    """Template compatibility levels"""
    FULL = "full"
    PARTIAL = "partial"
    INCOMPATIBLE = "incompatible"
    UNKNOWN = "unknown"


class TemplateRating(BaseModel):
    """Template community rating and feedback"""
    average_rating: float = Field(ge=0.0, le=5.0, description="Average user rating (0-5)")
    total_ratings: int = Field(ge=0, description="Total number of ratings")
    rating_distribution: Dict[int, int] = Field(
        default_factory=lambda: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
        description="Distribution of ratings by score"
    )
    
    @validator('rating_distribution')
    def validate_rating_distribution(cls, v):
        """Validate rating distribution keys"""
        expected_keys = {1, 2, 3, 4, 5}
        if set(v.keys()) != expected_keys:
            raise ValueError("Rating distribution must have keys 1-5")
        return v


class TemplateMetrics(BaseModel):
    """Template usage and performance metrics"""
    total_deployments: int = Field(ge=0, default=0, description="Total number of deployments")
    successful_deployments: int = Field(ge=0, default=0, description="Successful deployments")
    failed_deployments: int = Field(ge=0, default=0, description="Failed deployments")
    average_deployment_time_minutes: float = Field(ge=0, default=0, description="Average deployment time")
    last_deployment_at: Optional[datetime] = Field(default=None, description="Last deployment timestamp")
    
    @validator('successful_deployments', 'failed_deployments')
    def validate_deployment_counts(cls, v, values):
        """Validate deployment counts don't exceed total"""
        total = values.get('total_deployments', 0)
        if v > total:
            raise ValueError("Deployment count cannot exceed total deployments")
        return v

    def get_success_rate(self) -> float:
        """Calculate deployment success rate as percentage"""
        if self.total_deployments == 0:
            return 0.0
        return round((self.successful_deployments / self.total_deployments) * 100, 2)

    class Config:
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }


class TemplateCompatibility(BaseModel):
    """Template compatibility information"""
    proxmox_versions: List[str] = Field(default_factory=list, description="Compatible Proxmox versions")
    k3s_versions: List[str] = Field(default_factory=list, description="Compatible K3s versions")
    opentofu_versions: List[str] = Field(default_factory=list, description="Compatible OpenTofu versions")
    ansible_versions: List[str] = Field(default_factory=list, description="Compatible Ansible versions")
    packer_versions: List[str] = Field(default_factory=list, description="Compatible Packer versions")
    os_compatibility: Dict[str, CompatibilityLevel] = Field(
        default_factory=dict, description="OS compatibility levels"
    )
    
    @validator('proxmox_versions', 'k3s_versions', 'opentofu_versions', 'ansible_versions', 'packer_versions')
    def validate_version_format(cls, v):
        """Validate version strings follow semantic versioning"""
        for ver in v:
            try:
                version.Version(ver)
            except version.InvalidVersion:
                raise ValueError(f"Version '{ver}' must follow semantic versioning format")
        return v


class TemplateDependency(BaseModel):
    """Template dependency information"""
    template_id: str = Field(..., description="Required template identifier")
    version_constraint: str = Field(default=">=1.0.0", description="Version constraint")
    relationship_type: str = Field(default="requires", description="Dependency relationship")
    optional: bool = Field(default=False, description="Whether dependency is optional")
    
    @validator('version_constraint')
    def validate_version_constraint(cls, v):
        """Validate version constraint format"""
        constraint_pattern = r'^(>=|>|<=|<|==|!=|\^|~)?[\d\.\*x]+$'
        if not re.match(constraint_pattern, v):
            raise ValueError("Version constraint must follow semver constraint format")
        return v


class CatalogEntry(BaseModel):
    """Individual template entry in the catalog"""
    # Core template information
    template_id: str = Field(..., description="Unique template identifier")
    name: str = Field(..., min_length=1, description="Template display name")
    version: str = Field(..., description="Template version")
    description: str = Field(..., min_length=1, description="Template description")
    
    # Classification
    category: str = Field(..., description="Template category")
    tags: List[str] = Field(default_factory=list, description="Search and classification tags")
    status: TemplateStatus = Field(default=TemplateStatus.ACTIVE, description="Template lifecycle status")
    
    # Source information
    source_type: CatalogSource = Field(..., description="Template source type")
    source_url: str = Field(..., description="Template source location")
    source_path: Optional[str] = Field(default=None, description="Path within source")
    source_revision: Optional[str] = Field(default=None, description="Source revision/commit")
    
    # Metadata
    author: str = Field(..., description="Template author")
    maintainer: str = Field(..., description="Current maintainer")
    license: str = Field(default="MIT", description="Template license")
    documentation_url: Optional[str] = Field(default=None, description="Documentation URL")
    repository_url: Optional[str] = Field(default=None, description="Source repository URL")
    
    # Dependencies and compatibility
    dependencies: List[TemplateDependency] = Field(default_factory=list, description="Template dependencies")
    compatibility: TemplateCompatibility = Field(
        default_factory=TemplateCompatibility, description="Compatibility information"
    )
    
    # Usage metrics
    metrics: TemplateMetrics = Field(default_factory=TemplateMetrics, description="Usage metrics")
    rating: TemplateRating = Field(default_factory=TemplateRating, description="Community rating")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Entry creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    last_verified_at: Optional[datetime] = Field(default=None, description="Last verification timestamp")
    
    # Administrative
    featured: bool = Field(default=False, description="Whether template is featured")
    verified: bool = Field(default=False, description="Whether template is verified")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @validator('template_id')
    def validate_template_id_format(cls, v):
        """Validate template ID format"""
        if not re.match(r'^[a-z][a-z0-9-]*-v\d+\.\d+\.\d+$', v):
            raise ValueError("Template ID must follow format: name-vX.Y.Z")
        return v

    @validator('version')
    def validate_version_format(cls, v):
        """Validate version follows semantic versioning"""
        try:
            version.Version(v)
        except version.InvalidVersion:
            raise ValueError("Version must follow semantic versioning format")
        return v

    @validator('tags')
    def validate_tags_format(cls, v):
        """Validate tag format"""
        tag_pattern = r'^[a-z0-9-]+$'
        for tag in v:
            if not re.match(tag_pattern, tag):
                raise ValueError(f"Tag '{tag}' must contain only lowercase letters, numbers, and hyphens")
        return v

    def is_compatible_with_os(self, os_name: str) -> CompatibilityLevel:
        """Check compatibility with specific OS"""
        return self.compatibility.os_compatibility.get(os_name, CompatibilityLevel.UNKNOWN)

    def supports_version(self, component: str, version_str: str) -> bool:
        """Check if template supports specific component version"""
        version_lists = {
            'proxmox': self.compatibility.proxmox_versions,
            'k3s': self.compatibility.k3s_versions,
            'opentofu': self.compatibility.opentofu_versions,
            'ansible': self.compatibility.ansible_versions,
            'packer': self.compatibility.packer_versions
        }
        
        versions = version_lists.get(component, [])
        return version_str in versions

    def get_display_summary(self) -> Dict[str, Any]:
        """Get summary for catalog display"""
        return {
            "template_id": self.template_id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "category": self.category,
            "status": self.status,
            "author": self.author,
            "tags": self.tags,
            "rating": {
                "average": self.rating.average_rating,
                "total": self.rating.total_ratings
            },
            "metrics": {
                "total_deployments": self.metrics.total_deployments,
                "success_rate": self.metrics.get_success_rate()
            },
            "featured": self.featured,
            "verified": self.verified,
            "updated_at": self.updated_at.isoformat()
        }


class CatalogFilter(BaseModel):
    """Template catalog filtering criteria"""
    categories: List[str] = Field(default_factory=list, description="Filter by categories")
    tags: List[str] = Field(default_factory=list, description="Filter by tags")
    status: List[TemplateStatus] = Field(default_factory=list, description="Filter by status")
    author: Optional[str] = Field(default=None, description="Filter by author")
    min_rating: Optional[float] = Field(default=None, ge=0.0, le=5.0, description="Minimum rating")
    compatible_os: Optional[str] = Field(default=None, description="Must be compatible with OS")
    featured_only: bool = Field(default=False, description="Show only featured templates")
    verified_only: bool = Field(default=False, description="Show only verified templates")
    
    # Version compatibility filters
    proxmox_version: Optional[str] = Field(default=None, description="Required Proxmox version")
    k3s_version: Optional[str] = Field(default=None, description="Required K3s version")
    opentofu_version: Optional[str] = Field(default=None, description="Required OpenTofu version")

    class Config:
        use_enum_values = True


class CatalogSearchQuery(BaseModel):
    """Template catalog search query"""
    query: str = Field(..., min_length=1, description="Search query text")
    filters: CatalogFilter = Field(default_factory=CatalogFilter, description="Additional filters")
    sort_by: str = Field(default="relevance", description="Sort criteria")
    sort_order: str = Field(default="desc", description="Sort order (asc/desc)")
    limit: int = Field(default=20, ge=1, le=100, description="Maximum results to return")
    offset: int = Field(default=0, ge=0, description="Results offset for pagination")

    @validator('sort_by')
    def validate_sort_criteria(cls, v):
        """Validate sort criteria"""
        valid_criteria = {
            'relevance', 'name', 'created_at', 'updated_at', 'rating', 
            'total_deployments', 'success_rate'
        }
        if v not in valid_criteria:
            raise ValueError(f"Sort criteria must be one of: {valid_criteria}")
        return v

    @validator('sort_order')
    def validate_sort_order(cls, v):
        """Validate sort order"""
        if v not in ['asc', 'desc']:
            raise ValueError("Sort order must be 'asc' or 'desc'")
        return v


class TemplateCatalog(BaseModel):
    """
    Centralized registry for discovering and managing infrastructure templates
    """
    # Catalog identity
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique catalog identifier")
    name: str = Field(..., min_length=1, description="Catalog display name")
    description: str = Field(..., description="Catalog purpose and scope")
    
    # Configuration
    base_url: Optional[str] = Field(default=None, description="Base URL for template sources")
    default_source: CatalogSource = Field(default=CatalogSource.LOCAL, description="Default template source")
    auto_update_enabled: bool = Field(default=True, description="Automatic catalog updates")
    verification_required: bool = Field(default=False, description="Require template verification")
    
    # Catalog contents
    entries: List[CatalogEntry] = Field(default_factory=list, description="Template catalog entries")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Catalog creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    last_sync_at: Optional[datetime] = Field(default=None, description="Last synchronization timestamp")
    
    # Statistics
    total_templates: int = Field(default=0, ge=0, description="Total number of templates")
    active_templates: int = Field(default=0, ge=0, description="Number of active templates")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    @root_validator
    def update_statistics(cls, values):
        """Update catalog statistics based on entries"""
        entries = values.get('entries', [])
        values['total_templates'] = len(entries)
        values['active_templates'] = len([e for e in entries if e.status == TemplateStatus.ACTIVE])
        values['updated_at'] = datetime.utcnow()
        return values

    def add_template(self, entry: CatalogEntry) -> bool:
        """Add template entry to catalog"""
        # Check if template already exists
        existing = self.get_template(entry.template_id)
        if existing:
            return False
        
        self.entries.append(entry)
        self.total_templates = len(self.entries)
        self.active_templates = len([e for e in self.entries if e.status == TemplateStatus.ACTIVE])
        self.updated_at = datetime.utcnow()
        return True

    def update_template(self, template_id: str, entry: CatalogEntry) -> bool:
        """Update existing template entry"""
        for i, existing_entry in enumerate(self.entries):
            if existing_entry.template_id == template_id:
                entry.updated_at = datetime.utcnow()
                self.entries[i] = entry
                self.updated_at = datetime.utcnow()
                return True
        return False

    def remove_template(self, template_id: str) -> bool:
        """Remove template from catalog"""
        for i, entry in enumerate(self.entries):
            if entry.template_id == template_id:
                del self.entries[i]
                self.total_templates = len(self.entries)
                self.active_templates = len([e for e in self.entries if e.status == TemplateStatus.ACTIVE])
                self.updated_at = datetime.utcnow()
                return True
        return False

    def get_template(self, template_id: str) -> Optional[CatalogEntry]:
        """Get template entry by ID"""
        for entry in self.entries:
            if entry.template_id == template_id:
                return entry
        return None

    def search_templates(self, query: CatalogSearchQuery) -> List[CatalogEntry]:
        """Search templates based on query criteria"""
        results = self.entries.copy()
        
        # Text search
        if query.query:
            query_lower = query.query.lower()
            results = [
                entry for entry in results
                if (query_lower in entry.name.lower() or 
                    query_lower in entry.description.lower() or
                    any(query_lower in tag for tag in entry.tags))
            ]
        
        # Apply filters
        results = self._apply_filters(results, query.filters)
        
        # Sort results
        results = self._sort_results(results, query.sort_by, query.sort_order)
        
        # Apply pagination
        start_idx = query.offset
        end_idx = start_idx + query.limit
        return results[start_idx:end_idx]

    def _apply_filters(self, entries: List[CatalogEntry], filters: CatalogFilter) -> List[CatalogEntry]:
        """Apply filters to template entries"""
        filtered = entries.copy()
        
        # Category filter
        if filters.categories:
            filtered = [e for e in filtered if e.category in filters.categories]
        
        # Tag filter
        if filters.tags:
            filtered = [e for e in filtered if any(tag in e.tags for tag in filters.tags)]
        
        # Status filter
        if filters.status:
            filtered = [e for e in filtered if e.status in filters.status]
        
        # Author filter
        if filters.author:
            filtered = [e for e in filtered if filters.author.lower() in e.author.lower()]
        
        # Rating filter
        if filters.min_rating is not None:
            filtered = [e for e in filtered if e.rating.average_rating >= filters.min_rating]
        
        # OS compatibility filter
        if filters.compatible_os:
            filtered = [
                e for e in filtered 
                if e.is_compatible_with_os(filters.compatible_os) in [
                    CompatibilityLevel.FULL, CompatibilityLevel.PARTIAL
                ]
            ]
        
        # Featured only filter
        if filters.featured_only:
            filtered = [e for e in filtered if e.featured]
        
        # Verified only filter
        if filters.verified_only:
            filtered = [e for e in filtered if e.verified]
        
        # Version compatibility filters
        if filters.proxmox_version:
            filtered = [e for e in filtered if e.supports_version('proxmox', filters.proxmox_version)]
        
        if filters.k3s_version:
            filtered = [e for e in filtered if e.supports_version('k3s', filters.k3s_version)]
        
        if filters.opentofu_version:
            filtered = [e for e in filtered if e.supports_version('opentofu', filters.opentofu_version)]
        
        return filtered

    def _sort_results(self, entries: List[CatalogEntry], sort_by: str, sort_order: str) -> List[CatalogEntry]:
        """Sort template entries by specified criteria"""
        reverse = sort_order == 'desc'
        
        if sort_by == 'name':
            return sorted(entries, key=lambda e: e.name, reverse=reverse)
        elif sort_by == 'created_at':
            return sorted(entries, key=lambda e: e.created_at, reverse=reverse)
        elif sort_by == 'updated_at':
            return sorted(entries, key=lambda e: e.updated_at, reverse=reverse)
        elif sort_by == 'rating':
            return sorted(entries, key=lambda e: e.rating.average_rating, reverse=reverse)
        elif sort_by == 'total_deployments':
            return sorted(entries, key=lambda e: e.metrics.total_deployments, reverse=reverse)
        elif sort_by == 'success_rate':
            return sorted(entries, key=lambda e: e.metrics.get_success_rate(), reverse=reverse)
        else:
            # Default to relevance (no sorting)
            return entries

    def get_categories(self) -> List[str]:
        """Get all available template categories"""
        categories = set()
        for entry in self.entries:
            categories.add(entry.category)
        return sorted(list(categories))

    def get_tags(self) -> List[str]:
        """Get all available template tags"""
        tags = set()
        for entry in self.entries:
            tags.update(entry.tags)
        return sorted(list(tags))

    def get_authors(self) -> List[str]:
        """Get all template authors"""
        authors = set()
        for entry in self.entries:
            authors.add(entry.author)
        return sorted(list(authors))

    def get_featured_templates(self, limit: int = 10) -> List[CatalogEntry]:
        """Get featured templates"""
        featured = [e for e in self.entries if e.featured and e.status == TemplateStatus.ACTIVE]
        # Sort by rating and deployment count
        featured.sort(key=lambda e: (e.rating.average_rating, e.metrics.total_deployments), reverse=True)
        return featured[:limit]

    def get_popular_templates(self, limit: int = 10) -> List[CatalogEntry]:
        """Get most popular templates by deployment count"""
        active_templates = [e for e in self.entries if e.status == TemplateStatus.ACTIVE]
        active_templates.sort(key=lambda e: e.metrics.total_deployments, reverse=True)
        return active_templates[:limit]

    def get_recent_templates(self, limit: int = 10) -> List[CatalogEntry]:
        """Get recently updated templates"""
        recent = [e for e in self.entries if e.status == TemplateStatus.ACTIVE]
        recent.sort(key=lambda e: e.updated_at, reverse=True)
        return recent[:limit]

    def get_catalog_statistics(self) -> Dict[str, Any]:
        """Get comprehensive catalog statistics"""
        if not self.entries:
            return {
                "total_templates": 0,
                "active_templates": 0,
                "categories": [],
                "average_rating": 0.0,
                "total_deployments": 0,
                "average_success_rate": 0.0
            }
        
        # Calculate statistics
        active_entries = [e for e in self.entries if e.status == TemplateStatus.ACTIVE]
        
        # Rating statistics
        ratings = [e.rating.average_rating for e in active_entries if e.rating.total_ratings > 0]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        # Deployment statistics
        total_deployments = sum(e.metrics.total_deployments for e in active_entries)
        success_rates = [e.metrics.get_success_rate() for e in active_entries if e.metrics.total_deployments > 0]
        avg_success_rate = sum(success_rates) / len(success_rates) if success_rates else 0.0
        
        return {
            "total_templates": self.total_templates,
            "active_templates": self.active_templates,
            "categories": self.get_categories(),
            "category_count": len(self.get_categories()),
            "tag_count": len(self.get_tags()),
            "author_count": len(self.get_authors()),
            "average_rating": round(avg_rating, 2),
            "total_deployments": total_deployments,
            "average_success_rate": round(avg_success_rate, 2),
            "last_updated": self.updated_at.isoformat(),
            "last_sync": self.last_sync_at.isoformat() if self.last_sync_at else None
        }

    def sync_catalog(self) -> bool:
        """Synchronize catalog with external sources"""
        # This would implement actual synchronization logic
        # For now, just update the sync timestamp
        self.last_sync_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        return True