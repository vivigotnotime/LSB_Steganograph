import subprocess
import sys
import platform


def install_requirements():

    print("=" * 60)
    print("🔐 STEGANOGRAPHY TOOL - SETUP")
    print("=" * 60)
    print(f"Python version: {sys.version}")
    print(f"Platform: {platform.system()} {platform.release()}")
    print("-" * 60)

    requirements = [
        "Pillow>=9.0.0",  # Image processing
    ]

    print("\n📦 Installing required packages...\n")

    # Install each package
    for package in requirements:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Successfully installed {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
            return False
        print()

    print("=" * 60)
    print("✅ SETUP COMPLETE! All dependencies installed.")
    print("=" * 60)
    print("\nYou can now run the Steganography Tool:")
    print("   python steganography_gui.py")
    print()

    return True


if __name__ == "__main__":
    install_requirements()