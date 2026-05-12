import os
import pytest

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


# Nginx tests
def test_nginx_installed(host):
    """Test that nginx package is installed"""
    assert host.package("nginx").is_installed


def test_nginx_running_and_enabled(host):
    """Test that nginx service is running and enabled"""
    app_service = host.service("nginx")
    assert app_service.is_running
    assert app_service.is_enabled


def test_nginx_listening(host):
    """Test that nginx is listening on port 8080 and 80"""
    assert host.socket("tcp://0.0.0.0:8080").is_listening
    assert host.socket("tcp://0.0.0.0:80").is_listening


def test_nginx_config_valid(host):
    """Test that nginx configuration is valid"""
    result = host.run("nginx -t")
    assert result.rc == 0


# Python runtime tests
def test_python3_installed(host):
    """Test that Python 3 is installed"""
    assert host.package("python3").is_installed


def test_python_version(host):
    """Test Python version"""
    result = host.run("python3 --version")
    assert "3.12" in result.stdout or "3.11" in result.stdout or "3.10" in result.stdout


def test_pip_installed(host):
    """Test that pip is installed"""
    assert host.package("python3-pip").is_installed


# Flask application tests
def test_flask_app_user_exists(host):
    """Test that the Flask application user exists"""
    assert host.user("flask_app").exists


def test_flask_app_directory_exists(host):
    """Test that the Flask application directory exists"""
    app_dir = host.file("/var/www/flask_app")
    assert app_dir.exists
    assert app_dir.is_directory


def test_flask_app_requirements_exists(host):
    """Test that requirements.txt exists"""
    req_file = host.file("/var/www/flask_app/requirements.txt")
    assert req_file.exists


def test_flask_venv_exists(host):
    """Test that Python virtual environment exists"""
    venv_dir = host.file("/var/www/flask_app/venv")
    assert venv_dir.exists
    assert venv_dir.is_directory


def test_flask_systemd_service_exists(host):
    """Test that Flask systemd service file exists"""
    service_file = host.file("/etc/systemd/system/flask_app.service")
    assert service_file.exists


def test_flask_app_running_and_enabled(host):
    """Test that Flask application service is running and enabled"""
    service = host.service("flask_app")
    assert service.is_running
    assert service.is_enabled


def test_flask_app_listening(host):
    """Test that Flask application is listening on port 5000"""
    assert host.socket("tcp://0.0.0.0:5000").is_listening


def test_flask_app_responds(host):
    """Test that Flask application responds to health check"""
    result = host.run("curl -s http://localhost:5000/health")
    assert result.rc == 0


def test_flask_app_hello_world(host):
    """Test that Flask application returns Hello World"""
    result = host.run("curl -s http://localhost:5000/")
    assert "Hello World" in result.stdout


# PostgreSQL database tests
def test_postgresql_installed(host):
    """Test that PostgreSQL is installed"""
    assert host.package("postgresql").is_installed


def test_postgresql_running_and_enabled(host):
    """Test that PostgreSQL service is running and enabled"""
    service = host.service("postgresql")
    assert service.is_running
    assert service.is_enabled


def test_postgresql_listening(host):
    """Test that PostgreSQL is listening on port 5432"""
    assert host.socket("tcp://127.0.0.1:5432").is_listening


def test_postgresql_database_exists(host):
    """Test that the Flask database exists"""
    result = host.run("sudo -u postgres psql -lqt | cut -d '|' -f 1 | grep -w flask_db")
    assert result.rc == 0


def test_postgresql_user_exists(host):
    """Test that the Flask database user exists"""
    result = host.run(
        "sudo -u postgres psql -tc \\\"SELECT 1 FROM pg_user WHERE usename = 'flask_user'\\\" | grep -q 1"
    )
    assert result.rc == 0


# Integration tests
def test_nginx_proxy_flask_app(host):
    """Test that nginx is proxying requests to Flask application"""
    result = host.run("curl -s http://localhost:80/")
    assert "Hello World" in result.stdout
    assert result.rc == 0


def test_application_stack_health(host):
    """Test overall application stack health"""
    # Test Python
    python_check = host.run("python3 -c 'print(\"OK\")'")
    assert python_check.rc == 0

    # Test Flask
    flask_check = host.run("curl -s http://localhost:5000/health")
    assert flask_check.rc == 0

    # Test Nginx
    nginx_check = host.run("curl -s http://localhost:80/health")
    assert nginx_check.rc == 0

    # Test Database
    db_check = host.run("sudo -u postgres psql -d flask_db -c 'SELECT 1'")
    assert db_check.rc == 0

