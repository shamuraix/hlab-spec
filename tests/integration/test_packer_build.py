"""
Integration test for Packer image build workflow
Tests multi-OS template creation and CIS Level 1 hardening
This test MUST fail initially - no Packer templates exist yet
"""
import pytest
import os
import json
import subprocess
import tempfile
from pathlib import Path


class TestPackerBuildWorkflow:
    """Integration test for Packer image building and hardening"""
    
    @pytest.fixture
    def packer_templates_dir(self):
        """Path to Packer templates directory"""
        return Path("templates/packer")
    
    def test_packer_installation_and_version(self):
        """Test Packer is available and compatible version"""
        try:
            result = subprocess.run(["packer", "version"], capture_output=True, text=True)
            assert result.returncode == 0, "Packer should be installed and accessible"
            
            version_output = result.stdout
            # Verify we have a recent version that supports required features
            assert "Packer v" in version_output, "Should return version information"
            
        except FileNotFoundError:
            pytest.skip("Packer not installed - install with: curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo apt-key add -")
    
    def test_rockylinux_9_base_template_exists(self, packer_templates_dir):
        """Test RockyLinux 9 base template exists and validates"""
        # This MUST fail - template doesn't exist yet
        rocky_template_dir = packer_templates_dir / "base-images" / "rockylinux-9"
        assert rocky_template_dir.exists(), "RockyLinux 9 template directory should exist"
        
        # Check for Packer HCL template file
        template_files = list(rocky_template_dir.glob("*.pkr.hcl"))
        assert len(template_files) > 0, "Should have at least one .pkr.hcl template file"
        
        # Validate template syntax
        for template_file in template_files:
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True
            )
            assert result.returncode == 0, f"Template {template_file} should be valid"
    
    def test_ubuntu_server_24_04_base_template_exists(self, packer_templates_dir):
        """Test Ubuntu Server 24.04 template exists and validates"""
        ubuntu_template_dir = packer_templates_dir / "base-images" / "ubuntu-server-24.04"
        assert ubuntu_template_dir.exists(), "Ubuntu Server 24.04 template directory should exist"
        
        template_files = list(ubuntu_template_dir.glob("*.pkr.hcl"))
        assert len(template_files) > 0, "Should have at least one .pkr.hcl template file"
        
        # Validate template syntax
        for template_file in template_files:
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True
            )
            assert result.returncode == 0, f"Template {template_file} should be valid"
    
    def test_debian_12_base_template_exists(self, packer_templates_dir):
        """Test Debian 12 template exists and validates"""
        debian_template_dir = packer_templates_dir / "base-images" / "debian-12"
        assert debian_template_dir.exists(), "Debian 12 template directory should exist"
        
        template_files = list(debian_template_dir.glob("*.pkr.hcl"))
        assert len(template_files) > 0, "Should have at least one .pkr.hcl template file"
        
        # Validate template syntax
        for template_file in template_files:
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True
            )
            assert result.returncode == 0, f"Template {template_file} should be valid"
    
    def test_cis_level1_hardening_provisioner_exists(self, packer_templates_dir):
        """Test CIS Level 1 hardening provisioner exists and validates"""
        hardening_dir = packer_templates_dir / "security-hardened" / "cis-level1"
        assert hardening_dir.exists(), "CIS Level 1 hardening directory should exist"
        
        # Should have Ansible provisioner configurations for each OS
        os_variants = ["rocky-linux", "ubuntu", "debian"]
        for os_variant in os_variants:
            provisioner_file = hardening_dir / f"{os_variant}-cis-l1.yml"
            assert provisioner_file.exists(), f"Should have {os_variant} CIS Level 1 provisioner"
    
    def test_k3s_node_application_template_exists(self, packer_templates_dir):
        """Test K3s node application template exists"""
        k3s_template_dir = packer_templates_dir / "application-images" / "k3s-node"
        assert k3s_template_dir.exists(), "K3s node template directory should exist"
        
        # Should have templates for each supported OS
        os_variants = ["rockylinux-9", "ubuntu-server-24.04", "debian-12"]
        for os_variant in os_variants:
            template_file = k3s_template_dir / f"{os_variant}.pkr.hcl"
            assert template_file.exists(), f"Should have K3s template for {os_variant}"
            
            # Validate template syntax
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True
            )
            assert result.returncode == 0, f"K3s template for {os_variant} should be valid"
    
    def test_packer_template_structure_follows_vmware_patterns(self, packer_templates_dir):
        """Test Packer templates follow VMware examples structure"""
        rocky_template_dir = packer_templates_dir / "base-images" / "rockylinux-9"
        
        # Check for expected files based on VMware Packer examples
        expected_files = [
            "variables.pkrvars.hcl",  # Variable definitions
            "rockylinux-9.pkr.hcl",   # Main template
            "build.sh",               # Build script
            "http/ks.cfg"            # Kickstart config
        ]
        
        for expected_file in expected_files:
            file_path = rocky_template_dir / expected_file
            assert file_path.exists(), f"Should have {expected_file} following VMware pattern"
    
    def test_cloud_init_configuration_present(self, packer_templates_dir):
        """Test templates include cloud-init configuration"""
        base_template_dirs = [
            packer_templates_dir / "base-images" / "rockylinux-9",
            packer_templates_dir / "base-images" / "ubuntu-server-24.04", 
            packer_templates_dir / "base-images" / "debian-12"
        ]
        
        for template_dir in base_template_dirs:
            # Check for cloud-init configuration files
            cloud_init_files = list(template_dir.glob("**/user-data*")) + \
                              list(template_dir.glob("**/cloud-init*"))
            assert len(cloud_init_files) > 0, f"Template {template_dir.name} should have cloud-init config"
    
    def test_ssh_key_management_configuration(self, packer_templates_dir):
        """Test templates include proper SSH key management"""
        rocky_template = packer_templates_dir / "base-images" / "rockylinux-9" / "rockylinux-9.pkr.hcl"
        
        if rocky_template.exists():
            template_content = rocky_template.read_text()
            
            # Should reference SSH configuration
            assert "ssh" in template_content.lower(), "Template should configure SSH"
            assert "authorized_keys" in template_content or "ssh_key" in template_content, \
                "Template should handle SSH keys"
    
    def test_reduced_footprint_optimization_present(self, packer_templates_dir):
        """Test templates include reduced footprint optimizations"""
        debian_template = packer_templates_dir / "base-images" / "debian-12" / "debian-12.pkr.hcl"
        
        if debian_template.exists():
            template_content = debian_template.read_text()
            
            # Should include package cleanup and optimization
            optimization_keywords = ["clean", "autoremove", "purge", "minimize"]
            assert any(keyword in template_content.lower() for keyword in optimization_keywords), \
                "Template should include footprint optimization"
    
    def test_ansible_lockdown_roles_integration(self, packer_templates_dir):
        """Test Ansible-Lockdown roles are properly integrated"""
        hardening_dir = packer_templates_dir / "security-hardened" / "cis-level1"
        
        if hardening_dir.exists():
            # Check for Ansible playbook that uses Ansible-Lockdown roles
            playbook_files = list(hardening_dir.glob("*.yml")) + list(hardening_dir.glob("*.yaml"))
            assert len(playbook_files) > 0, "Should have Ansible playbooks for hardening"
            
            for playbook in playbook_files:
                playbook_content = playbook.read_text()
                
                # Should reference Ansible-Lockdown roles
                lockdown_indicators = ["ansible-lockdown", "RHEL8-CIS", "UBUNTU22-CIS", "DEBIAN11-CIS"]
                assert any(indicator in playbook_content for indicator in lockdown_indicators), \
                    f"Playbook {playbook} should use Ansible-Lockdown roles"
    
    def test_build_rocky_linux_9_base_image(self, packer_templates_dir):
        """Test building RockyLinux 9 base image (requires Proxmox access)"""
        rocky_template_dir = packer_templates_dir / "base-images" / "rockylinux-9"
        
        if not rocky_template_dir.exists():
            pytest.skip("RockyLinux template not implemented yet")
        
        # This test would require actual Proxmox access
        # For now, test the build validation only
        template_files = list(rocky_template_dir.glob("*.pkr.hcl"))
        
        for template_file in template_files:
            # Test build validation (dry run)
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True, cwd=str(rocky_template_dir)
            )
            assert result.returncode == 0, f"Template {template_file} should validate for build"
            
            # Note: Actual build would be:
            # packer build -var-file="variables.pkrvars.hcl" rockylinux-9.pkr.hcl
            # But this requires Proxmox infrastructure access
    
    def test_build_ubuntu_server_24_04_image(self, packer_templates_dir):
        """Test building Ubuntu Server 24.04 image (requires Proxmox access)"""
        ubuntu_template_dir = packer_templates_dir / "base-images" / "ubuntu-server-24.04"
        
        if not ubuntu_template_dir.exists():
            pytest.skip("Ubuntu template not implemented yet")
        
        template_files = list(ubuntu_template_dir.glob("*.pkr.hcl"))
        
        for template_file in template_files:
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True, cwd=str(ubuntu_template_dir)
            )
            assert result.returncode == 0, f"Ubuntu template {template_file} should validate"
    
    def test_build_debian_12_minimal_image(self, packer_templates_dir):
        """Test building Debian 12 minimal footprint image"""
        debian_template_dir = packer_templates_dir / "base-images" / "debian-12"
        
        if not debian_template_dir.exists():
            pytest.skip("Debian template not implemented yet")
        
        template_files = list(debian_template_dir.glob("*.pkr.hcl"))
        
        for template_file in template_files:
            result = subprocess.run(
                ["packer", "validate", str(template_file)],
                capture_output=True, text=True, cwd=str(debian_template_dir)
            )
            assert result.returncode == 0, f"Debian template {template_file} should validate"
    
    def test_cis_level1_hardening_application(self, packer_templates_dir):
        """Test CIS Level 1 hardening can be applied to all OS variants"""
        hardening_dir = packer_templates_dir / "security-hardened" / "cis-level1"
        
        if not hardening_dir.exists():
            pytest.skip("CIS hardening templates not implemented yet")
        
        # Test Ansible playbooks for syntax
        ansible_files = list(hardening_dir.glob("*.yml")) + list(hardening_dir.glob("*.yaml"))
        
        for ansible_file in ansible_files:
            result = subprocess.run(
                ["ansible-playbook", "--syntax-check", str(ansible_file)],
                capture_output=True, text=True
            )
            if result.returncode != 0:
                # If ansible-playbook not available, skip test
                if "not found" in result.stderr:
                    pytest.skip("Ansible not installed - install with: pip install ansible")
            
            assert result.returncode == 0, f"Ansible playbook {ansible_file} should have valid syntax"
    
    def test_k3s_optimized_image_builds(self, packer_templates_dir):
        """Test K3s optimized images can be built"""
        k3s_template_dir = packer_templates_dir / "application-images" / "k3s-node"
        
        if not k3s_template_dir.exists():
            pytest.skip("K3s node templates not implemented yet")
        
        os_variants = ["rockylinux-9", "ubuntu-server-24.04", "debian-12"]
        
        for os_variant in os_variants:
            template_file = k3s_template_dir / f"{os_variant}.pkr.hcl"
            if template_file.exists():
                result = subprocess.run(
                    ["packer", "validate", str(template_file)],
                    capture_output=True, text=True, cwd=str(k3s_template_dir)
                )
                assert result.returncode == 0, f"K3s template for {os_variant} should validate"
    
    def test_image_build_performance_requirements(self, packer_templates_dir):
        """Test image builds meet performance requirements"""
        # Image builds should complete within reasonable time
        # For testing, we validate the templates are optimized for speed
        
        rocky_template = packer_templates_dir / "base-images" / "rockylinux-9" / "rockylinux-9.pkr.hcl"
        
        if rocky_template.exists():
            template_content = rocky_template.read_text()
            
            # Should use parallel execution optimizations
            performance_optimizations = [
                "headless",  # Headless mode for speed
                "ssh_timeout",  # Proper timeout configuration
                "boot_wait"  # Optimized boot wait time
            ]
            
            for optimization in performance_optimizations:
                assert optimization in template_content, \
                    f"Template should include {optimization} for performance"
    
    def test_template_consistency_across_os_variants(self, packer_templates_dir):
        """Test templates maintain consistency across OS variants"""
        base_images_dir = packer_templates_dir / "base-images"
        
        if not base_images_dir.exists():
            pytest.skip("Base images not implemented yet")
        
        os_dirs = ["rockylinux-9", "ubuntu-server-24.04", "debian-12"]
        template_structures = []
        
        for os_dir in os_dirs:
            os_path = base_images_dir / os_dir
            if os_path.exists():
                files = [f.name for f in os_path.iterdir()]
                template_structures.append(set(files))
        
        if len(template_structures) > 1:
            # Check that templates have similar structure
            common_files = template_structures[0].intersection(*template_structures[1:])
            assert len(common_files) > 0, "Templates should share common structure files"
    
    def test_image_metadata_and_versioning(self, packer_templates_dir):
        """Test images include proper metadata and versioning"""
        rocky_template_dir = packer_templates_dir / "base-images" / "rockylinux-9"
        
        if rocky_template_dir.exists():
            template_files = list(rocky_template_dir.glob("*.pkr.hcl"))
            
            for template_file in template_files:
                template_content = template_file.read_text()
                
                # Should include version and metadata
                metadata_fields = ["version", "description", "created_by"]
                for field in metadata_fields:
                    assert field in template_content.lower(), \
                        f"Template should include {field} metadata"