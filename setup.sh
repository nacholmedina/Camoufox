#!/bin/bash

# Raincatcher Login Tester - Setup Script
# This script installs all necessary dependencies

echo "================================================"
echo "Raincatcher Login Tester - Setup Script"
echo "================================================"

# Update package lists
echo "Updating package lists..."
sudo apt-get update -qq

# Install Python dependencies
echo "Installing Python packages..."
pip install --upgrade pip
pip install playwright==1.41.0
pip install camoufox==0.3.8
pip install undetected-chromedriver==3.5.4
pip install selenium==4.16.0
pip install fake-useragent==1.4.0
pip install httpx==0.26.0
pip install colorama==0.4.6

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium
playwright install-deps

# Install additional dependencies for Camoufox
echo "Setting up Camoufox..."
pip install camoufox[stealth]

# Create output directory
echo "Creating output directory..."
mkdir -p /home/claude/test_outputs

# Set permissions
chmod +x raincatcher_login_test.py
chmod +x raincatcher_camoufox_test.py
chmod +x raincatcher_test_suite.py

echo ""
echo "================================================"
echo "Setup completed successfully!"
echo "================================================"
echo ""
echo "Available test scripts:"
echo "1. raincatcher_login_test.py - Basic Playwright test with fingerprinting"
echo "2. raincatcher_camoufox_test.py - Camoufox-based test"
echo "3. raincatcher_test_suite.py - Comprehensive test suite with all engines"
echo ""
echo "Usage examples:"
echo "  python3 raincatcher_login_test.py"
echo "  python3 raincatcher_camoufox_test.py"
echo "  python3 raincatcher_test_suite.py"
echo ""
echo "Remember to update the password in the scripts before running!"
echo "================================================"
