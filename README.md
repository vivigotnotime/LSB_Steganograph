# 🔐 Secure Steganography Tool

A professional-grade Python application designed to conceal sensitive text and binary files within digital images using **Least Significant Bit (LSB)** encoding, reinforced with **SHA-256** hashing and **XOR** encryption.

---

## 🚀 Overview
This tool allows users to hide data inside carrier images (PNG/BMP) with zero visual degradation. It utilizes custom-built data structures to optimize memory management and provides a sleek, dark-themed GUI for ease of use.

### Key Features
* **Multi-Format Support**: Hide plain text or entire binary files (PDF, ZIP, etc.).
* **Multi-Layer Security**: 
    * **SHA-256**: For secure password hashing and integrity verification.
    * **XOR Cipher**: For payload encryption before embedding.
* **Custom Data Structures**: Includes a manual implementation of a Doubly Linked List for history tracking and a Dynamic Array for pixel processing.
* **Visual Imperceptibility**: Uses LSB techniques to ensure modifications are invisible to the Human Visual System (HVS).
* **Operation History**: Tracks your encoding/decoding activities locally via JSON persistence.

---

## 🛠️ Project Structure
```text
├── custom_data_structures.py  # Layer 1: Custom Linked List, PixelArray, & BitStream
├── steganography_engine.py     # Layer 2: Encryption & LSB Embedding Logic
├── main_gui.py                # Layer 3: Tkinter User Interface
├── setup_requirements.py      # Automated dependency installer
└── unit_test.py               # Comprehensive test suite for core logic
```
⚙️ Installation & Setup

    Clone the repository:
    Bash

    git clone [https://github.com/vivigotnotime/LSB_Steganography.git](https://github.com/vivigotnotime/LSB_Steganography.git)
    cd LSB_Steganography

    Run the automated setup:
    The tool requires the Pillow library for image processing. Run the provided setup script:
    Bash

    python setup_requirements.py

    Launch the application:
    Bash

    python main_gui.py

🧪 Running Tests

To ensure all components are functioning correctly (BitStream, XOR logic, etc.), run the unit tests:
Bash

python unit_test.py

📖 Methodology
Encoding Process

    Input: User provides an image, a password, and the secret data.

    Encryption: Data is XOR-encrypted using a key derived from the SHA-256 hash of the password.

    Randomization: A PRNG (Pseudo-Random Number Generator) uses a seed to scramble the pixel selection order.

    Embedding: Bits are injected into the Least Significant Bits of the RGB channels.

    Persistence: The operation is recorded in the StegoLinkedList and saved to history.

Decoding Process

    The tool uses the password to regenerate the exact same random pixel sequence.

    Bits are extracted and reassembled into bytes.

    The XOR cipher is reversed to reveal the plaintext.

    A SHA-256 hash comparison verifies that the data has not been tampered with.

