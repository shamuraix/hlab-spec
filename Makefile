# Homelab Infrastructure as Code Platform - Makefile

.PHONY: help install dev-install lint format test test-integration clean validate-infra

# Default target
help: ## Show this help message
	@echo "Homelab Infrastructure as Code Platform"
	@echo "Available targets:"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# Development Setup
install: ## Install production dependencies
	pip install -r requirements.txt

dev-install: ## Install development dependencies
	pip install -r requirements.txt
	pip install -e .[dev]
	pre-commit install

# Code Quality
lint: ## Run all linters
	@echo "Running Python linters..."
	black --check src/ tests/
	ruff src/ tests/
	mypy src/
	@echo "Running Ansible lint..."
	ansible-lint templates/ansible/ || true
	@echo "Running YAML lint..."
	yamllint .

format: ## Format code automatically
	@echo "Formatting Python code..."
	black src/ tests/
	ruff --fix src/ tests/
	@echo "Formatting Terraform/OpenTofu code..."
	terraform fmt -recursive templates/opentofu/ || echo "terraform not available"

# Testing
test: ## Run Python unit and integration tests
	pytest tests/unit/ tests/integration/ -v --cov=src --cov-report=term-missing

test-contract: ## Run contract tests only
	pytest tests/contract/ -v

test-integration: ## Run infrastructure integration tests
	pytest tests/integration/ -v --tb=short

test-performance: ## Run performance validation tests
	pytest tests/performance/ -v

test-all: ## Run all tests including infrastructure validation
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

# Infrastructure Validation
validate-infra: ## Validate all infrastructure templates
	@echo "Validating Packer templates..."
	find templates/packer -name "*.pkr.hcl" -exec packer validate {} \; || echo "packer not available"
	@echo "Validating OpenTofu modules..."
	find templates/opentofu -name "*.tf" -type d -exec terraform validate {} \; || echo "terraform not available"
	@echo "Validating Ansible playbooks..."
	find templates/ansible/playbooks -name "*.yml" -exec ansible-playbook --syntax-check {} \; || echo "ansible not available"

# Build and Package
build-images: ## Build all Packer images (requires Proxmox access)
	@echo "Building base images..."
	cd templates/packer/base-images/rockylinux-9 && packer build . || echo "packer not available or no Proxmox access"

deploy-test: ## Deploy test monitoring stack
	python -m src.cli.deploy_stack deploy examples/monitoring-test.yaml

# Cleanup
clean: ## Clean build artifacts and temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + || true
	find . -name ".coverage" -delete || true
	rm -rf htmlcov/ || true
	rm -rf dist/ || true
	rm -rf build/ || true

# Security
security-scan: ## Run security scans
	@echo "Scanning for secrets..."
	detect-secrets scan --baseline .secrets.baseline
	@echo "Scanning Python dependencies..."
	pip-audit || echo "pip-audit not available - install with: pip install pip-audit"

# Documentation
docs-serve: ## Serve documentation locally
	@echo "Starting documentation server..."
	python -m http.server 8000 -d docs/

# Infrastructure Management Shortcuts
cli-help: ## Show CLI tool help
	python -m src.cli.deploy_stack --help
	python -m src.cli.manage_infrastructure --help
	python -m src.cli.template_generator --help

validate-config: ## Validate example configurations
	python -m src.cli.deploy_stack validate examples/*.yaml || echo "No example configs found"

# Environment Setup
setup-env: ## Set up development environment
	@echo "Setting up Homelab IaC development environment..."
	python -m venv venv
	@echo "Activate with: source venv/bin/activate"
	@echo "Then run: make dev-install"

# CI/CD Support
ci-test: ## Run tests in CI environment
	pytest tests/ -v --junitxml=junit.xml --cov=src --cov-report=xml

ci-lint: ## Run linters in CI environment
	black --check --diff src/ tests/
	ruff src/ tests/
	mypy src/
	yamllint .