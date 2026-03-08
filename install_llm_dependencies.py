#!/usr/bin/env python3
"""
Install multi-model provider dependencies script
"""
import subprocess
import sys
import os

def install_package(package):
    """Install a Python package"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    """Main function"""
    print("🚀 Starting installation of multi-model provider dependencies...")

    # Packages to install
    packages = [
        "openai>=1.0.0",           # OpenAI
        "google-generativeai>=0.3.0",  # Google Gemini
        "requests>=2.25.0",        # SiliconFlow (HTTP requests)
        "dashscope>=1.10.0",       # Alibaba Qwen (if not already installed)
    ]

    success_count = 0
    total_count = len(packages)

    for package in packages:
        if install_package(package):
            success_count += 1

    print(f"\n📊 Installation results: {success_count}/{total_count} packages installed successfully")

    if success_count == total_count:
        print("🎉 All dependencies installed! You can now use the multi-model provider feature.")
        print("\n📝 Usage instructions:")
        print("1. Start the system: python backend/main.py")
        print("2. Visit the settings page to configure API keys")
        print("3. Select your preferred AI model provider")
        print("4. Start using the AI auto-clip feature")
    else:
        print("⚠️  Some dependencies failed to install. Please check your network connection or manually install the failed packages.")
        print("Manual install command:")
        for package in packages:
            print(f"  pip install {package}")

if __name__ == "__main__":
    main()
