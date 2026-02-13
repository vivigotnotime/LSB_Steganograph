import unittest
import tempfile
import os
import sys
import warnings
from PIL import Image

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from custom_data_structures import (
        StegoLinkedList,
        PixelArray,
        BitStream,
        StegoMetadata
    )
    from steganography_engine import SteganographyEngine

    IMPORT_SUCCESS = True
except ImportError as e:
    print(f"Import Error: {e}")
    print("Please make sure all files are in the same directory:")
    print("1. custom_data_structures.py")
    print("2. steganography_engine.py")
    print("3. unit_test.py")
    IMPORT_SUCCESS = False


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestStegoLinkedList(unittest.TestCase):
    """Test the custom linked list implementation"""

    def test_append_and_clear(self):
        ll = StegoLinkedList(max_size=3)
        ll.append("A")
        ll.append("B")
        self.assertEqual(ll.size, 2)
        self.assertEqual(ll.to_list(), ["A", "B"])

        ll.clear()
        self.assertEqual(ll.size, 0)
        self.assertEqual(ll.to_list(), [])

    def test_max_size_enforcement(self):
        ll = StegoLinkedList(max_size=3)
        for i in range(5):
            ll.append(f"item_{i}")

        self.assertEqual(ll.size, 3)
        self.assertEqual(ll.head.data, "item_2")
        self.assertEqual(ll.tail.data, "item_4")


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestPixelArray(unittest.TestCase):
    """Test the custom PixelArray implementation"""

    def test_basic_operations(self):
        pa = PixelArray()
        pa.append(10)
        pa.append(20)
        pa.append(30)

        self.assertEqual(len(pa), 3)
        self.assertEqual(pa.get(0), 10)
        self.assertEqual(pa.get(1), 20)
        self.assertEqual(pa.get(2), 30)

        self.assertTrue(pa.set(1, 25))
        self.assertEqual(pa.get(1), 25)

        self.assertEqual(pa.to_list(), [10, 25, 30])


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestBitStream(unittest.TestCase):
    """Test the custom BitStream implementation"""

    def test_bit_operations(self):
        bs = BitStream()
        bs.write_bit(1)
        bs.write_bit(0)
        bs.write_bit(1)

        self.assertEqual(bs.get_length(), 3)

        bs.reset()
        self.assertEqual(bs.read_bit(), 1)
        self.assertEqual(bs.read_bit(), 0)
        self.assertEqual(bs.read_bit(), 1)

    def test_byte_operations(self):
        bs = BitStream()
        bs.write_byte(65)  # ASCII 'A'

        bs.reset()
        self.assertEqual(bs.read_byte(), 65)


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestStegoMetadata(unittest.TestCase):
    """Test the custom metadata structure"""

    def test_metadata_operations(self):
        md = StegoMetadata()
        md.set_data_hash("test_hash_123")

        self.assertEqual(md.data_hash, "test_hash_123")

        md_str = md.to_string()
        self.assertIn("version=2.0", md_str)
        self.assertIn("data_hash=test_hash_123", md_str)

        # Test parsing
        parsed_md = StegoMetadata.from_string(md_str)
        self.assertEqual(parsed_md.data_hash, "test_hash_123")


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestSteganographyEngine(unittest.TestCase):
    """Test the main steganography engine"""

    def setUp(self):
        self.engine = SteganographyEngine()

        # Create a test image
        self.test_image_path = tempfile.mktemp(suffix='.png')
        img = Image.new('RGB', (50, 50), color='white')
        img.save(self.test_image_path)
        img.close()

    def tearDown(self):
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)

    def test_password_hashing(self):
        """Test that password hashing is deterministic"""
        hash1 = self.engine.get_password_hash("mypassword")
        hash2 = self.engine.get_password_hash("mypassword")
        hash3 = self.engine.get_password_hash("different")

        self.assertEqual(hash1, hash2)
        self.assertNotEqual(hash1, hash3)
        self.assertEqual(len(hash1), 64)  # SHA-256 = 64 hex chars

    def test_xor_encryption(self):
        """Test XOR encryption round trip"""
        data = "Hello, World!"
        key = "secret_key"

        encrypted = self.engine.xor_crypt(data, key)
        self.assertNotEqual(encrypted, data)  # Should be encrypted

        decrypted = self.engine.xor_crypt(encrypted, key)
        self.assertEqual(decrypted, data)  # Should decrypt back

    def test_xor_empty_key(self):
        """Test XOR with empty key"""
        data = "test data"
        key = ""

        result = self.engine.xor_crypt(data, key)
        self.assertEqual(result, data)  # Empty key = no encryption

    def test_calculate_capacity(self):
        """Test image capacity calculation"""
        capacity = self.engine.calculate_capacity(self.test_image_path)
        # 50x50 image, 3 channels, 8 bits per char
        expected = (50 * 50 * 3) // 8
        self.assertEqual(capacity, expected)

    def test_get_random_pixel_order(self):
        """Test deterministic pixel ordering"""
        seed = 12345
        total_pixels = 10

        order1 = self.engine.get_random_pixel_order(total_pixels, seed)
        order2 = self.engine.get_random_pixel_order(total_pixels, seed)

        # Same seed should produce same order
        self.assertEqual(order1.to_list(), order2.to_list())

        # Should contain all indices
        indices = order1.to_list()
        self.assertEqual(sorted(indices), list(range(total_pixels)))


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestBasicSteganographyOperations(unittest.TestCase):
    """Test basic steganography operations with small data"""

    def setUp(self):
        self.engine = SteganographyEngine()

        # Create a small test image
        self.small_image = tempfile.mktemp(suffix='.png')
        img = Image.new('RGB', (30, 30), color='white')
        img.save(self.small_image)
        img.close()

        # Create a medium test image
        self.medium_image = tempfile.mktemp(suffix='.png')
        img = Image.new('RGB', (100, 100), color='white')
        img.save(self.medium_image)
        img.close()

    def tearDown(self):
        for file_path in [self.small_image, self.medium_image]:
            if os.path.exists(file_path):
                os.remove(file_path)

    def test_small_text_encoding(self):
        """Test encoding and decoding a small text message"""
        password = "test123"
        message = "Hi"

        try:
            # Encode
            output_path = self.engine.encode(
                input_image=self.medium_image,
                password=password,
                data_type="TEXT",
                data_content=message,
                filename=None
            )

            self.assertTrue(os.path.exists(output_path))

            # Decode
            result = self.engine.decode(
                input_image=output_path,
                password=password
            )

            self.assertIsNotNone(result)
            self.assertEqual(result["type"], "TEXT")
            self.assertEqual(result["data"], message)
            self.assertTrue(result["integrity_verified"])

            # Clean up
            if os.path.exists(output_path):
                os.remove(output_path)

        except ValueError as e:
            if "Data too large" in str(e):
                self.skipTest("Image too small for test")

    def test_data_too_large(self):
        """Test error when data is too large"""
        # Create a tiny image
        tiny_image = tempfile.mktemp(suffix='.png')
        img = Image.new('RGB', (5, 5), color='white')
        img.save(tiny_image)
        img.close()

        # Try to encode data that's definitely too large
        large_data = "X" * 100

        with self.assertRaises(ValueError) as context:
            self.engine.encode(
                input_image=tiny_image,
                password="test",
                data_type="TEXT",
                data_content=large_data,
                filename=None
            )

        self.assertIn("Data too large", str(context.exception))

        # Clean up
        if os.path.exists(tiny_image):
            os.remove(tiny_image)

    def test_wrong_password_handling(self):
        """Test that wrong password raises an error"""
        password = "correct_password"
        message = "Test"

        try:
            # Encode with correct password
            output_path = self.engine.encode(
                input_image=self.medium_image,
                password=password,
                data_type="TEXT",
                data_content=message,
                filename=None
            )

            self.assertTrue(os.path.exists(output_path))

            # Try to decode with wrong password - should raise ValueError
            with self.assertRaises(ValueError) as context:
                self.engine.decode(
                    input_image=output_path,
                    password="wrong_password"
                )

            # Verify it's the right error
            error_msg = str(context.exception).lower()
            self.assertTrue(any(keyword in error_msg for keyword in
                                ["wrong password", "no hidden data", "decryption failed"]))

            # Clean up
            if os.path.exists(output_path):
                os.remove(output_path)

        except ValueError as e:
            if "Data too large" in str(e):
                self.skipTest("Image too small for test")


@unittest.skipUnless(IMPORT_SUCCESS, "Required modules not imported")
class TestFileSteganography(unittest.TestCase):
    """Test file encoding/decoding operations"""

    def setUp(self):
        self.engine = SteganographyEngine()

        # Create a test image
        self.test_image = tempfile.mktemp(suffix='.png')
        img = Image.new('RGB', (150, 150), color='white')
        img.save(self.test_image)
        img.close()

    def tearDown(self):
        if os.path.exists(self.test_image):
            os.remove(self.test_image)

    def test_small_file_encoding(self):
        """Test encoding and decoding a small file"""
        password = "file_password"

        # Create a small test file
        test_file = tempfile.mktemp(suffix='.txt')

        # Write with newline='' to preserve exact line endings
        with open(test_file, 'w', encoding='utf-8', newline='') as f:
            f.write("This is a test file.\nLine 2.\nLine 3.")

        try:
            # Encode file
            output_path = self.engine.encode(
                input_image=self.test_image,
                password=password,
                data_type="FILE",
                data_content=test_file,
                filename="test.txt"
            )

            self.assertTrue(os.path.exists(output_path))

            # Decode file
            result = self.engine.decode(
                input_image=output_path,
                password=password
            )

            self.assertIsNotNone(result)
            self.assertEqual(result["type"], "FILE")
            self.assertEqual(result["filename"], "test.txt")
            self.assertTrue(result["integrity_verified"])

            # Read original file for comparison - read as binary to avoid line ending issues
            with open(test_file, 'rb') as f:
                original_content = f.read()

            # Compare decoded data (already in bytes)
            self.assertEqual(result["data"], original_content)

            # Clean up
            if os.path.exists(output_path):
                os.remove(output_path)
            if os.path.exists(test_file):
                os.remove(test_file)

        except ValueError as e:
            if "Data too large" in str(e):
                self.skipTest("Image too small for test")
            if os.path.exists(test_file):
                os.remove(test_file)


def run_tests():
    """Run all tests and display results"""
    print("=" * 60)
    print("STEGANOGRAPHY TOOL - UNIT TESTS")
    print("=" * 60)

    if not IMPORT_SUCCESS:
        print("❌ FAILED TO IMPORT MODULES")
        return 1

    # Load and run tests
    loader = unittest.TestLoader()

    test_suites = [
        loader.loadTestsFromTestCase(TestStegoLinkedList),
        loader.loadTestsFromTestCase(TestPixelArray),
        loader.loadTestsFromTestCase(TestBitStream),
        loader.loadTestsFromTestCase(TestStegoMetadata),
        loader.loadTestsFromTestCase(TestSteganographyEngine),
        loader.loadTestsFromTestCase(TestBasicSteganographyOperations),
        loader.loadTestsFromTestCase(TestFileSteganography),
    ]

    all_tests = unittest.TestSuite(test_suites)

    # Run with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(all_tests)

    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Total Tests Run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")

    if result.failures:
        print("\nFAILURES:")
        for i, (test, traceback) in enumerate(result.failures, 1):
            print(f"\n{i}. {test}")
            print("-" * 40)
            # Print only first few lines of traceback
            lines = traceback.split('\n')[:10]
            print('\n'.join(lines))

    if result.errors:
        print("\nERRORS:")
        for i, (test, traceback) in enumerate(result.errors, 1):
            print(f"\n{i}. {test}")
            print("-" * 40)
            lines = traceback.split('\n')[:10]
            print('\n'.join(lines))

    print("=" * 60)

    if result.wasSuccessful():
        print("✅ ALL TESTS PASSED!")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


def run_quick_test():
    """Run a quick smoke test"""
    print("Running Quick Smoke Test...")
    print("-" * 40)

    test_classes = [
        ("Linked List", TestStegoLinkedList),
        ("Pixel Array", TestPixelArray),
        ("Bit Stream", TestBitStream),
        ("Metadata", TestStegoMetadata),
        ("Engine Basics", TestSteganographyEngine),
    ]

    passed = 0
    failed = 0

    for name, test_class in test_classes:
        print(f"Testing {name}... ", end='')

        suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
        # Suppress output for quick test
        runner = unittest.TextTestRunner(verbosity=0, stream=open(os.devnull, 'w'))
        result = runner.run(suite)

        if result.wasSuccessful():
            print("✅")
            passed += 1
        else:
            print("❌")
            failed += 1

    print("-" * 40)
    print(f"Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("\n✅ ALL QUICK TESTS PASSED!")
        return 0
    else:
        print("\n❌ SOME QUICK TESTS FAILED")
        return 1


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Run steganography tool unit tests')
    parser.add_argument('--quick', action='store_true', help='Run quick smoke test only')

    args = parser.parse_args()

    if args.quick:
        exit_code = run_quick_test()
    else:
        exit_code = run_tests()

    sys.exit(exit_code)