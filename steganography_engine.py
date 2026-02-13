from PIL import Image
import os
import hashlib
import base64
import secrets
import string
import random
from datetime import datetime
from custom_data_structures import *


class SteganographyEngine:
    def __init__(self):
        self.binary_stream = BitStream()

    def get_password_hash(self, password):
        """Create a consistent hash from password"""
        salt = "STEGO_SALT_2024"
        return hashlib.sha256((password + salt).encode()).hexdigest()

    def get_password_seed(self, password):
        """Convert password hash to integer seed for random generator"""
        hash_hex = self.get_password_hash(password)
        # Use more of the hash for better randomness (64-bit seed)
        return int(hash_hex[:16], 16)

    def xor_crypt(self, data, key):
        """Simple XOR encryption/decryption"""
        result = []
        key_length = len(key)

        # Handle empty key case - return original data
        if key_length == 0:
            return data

        for i, char in enumerate(data):
            key_char = key[i % key_length]
            result.append(chr(ord(char) ^ ord(key_char)))

        return ''.join(result)

    def calculate_capacity(self, image_path):
        """Calculate how much data can be hidden"""
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                width, height = img.size
                total_pixels = width * height
                total_bits = total_pixels * 3  # 3 channels per pixel

                # Each character needs 8 bits
                max_chars = total_bits // 8

                return max_chars
        except Exception as e:
            print(f"Capacity calculation error: {e}")
            return 0

    def generate_password(self, password_var, confirm_password_var, mode_var=None):
        """Generate a strong random password"""
        chars = string.ascii_letters + string.digits + "!@#$%&"
        password = ''.join(secrets.choice(chars) for _ in range(12))
        password_var.set(password)

        if mode_var and mode_var.get() == "encode":
            confirm_password_var.set(password)

    def get_random_pixel_order(self, total_pixels, seed):
        """Generate deterministic random pixel order for scattering data"""
        rng = random.Random(seed)  # Independent Random instance

        # Use custom PixelArray
        pixel_indices = PixelArray(total_pixels)
        for i in range(total_pixels):
            pixel_indices.append(i)

        # Convert to list for shuffling, then back to PixelArray
        indices_list = pixel_indices.to_list()
        rng.shuffle(indices_list)

        shuffled_indices = PixelArray(total_pixels)
        for idx in indices_list:
            shuffled_indices.append(idx)

        return shuffled_indices

    def int_to_32bit_binary(self, number):
        """Convert integer to 32-bit binary string"""
        return format(number, '032b')

    def binary_to_int(self, binary_str):
        """Convert binary string to integer"""
        return int(binary_str, 2)

    def encode(self, input_image, password, data_type, data_content, filename=None):
        """Encode data into image with enhanced security"""
        # Get password hash and seed
        password_hash = self.get_password_hash(password)
        seed = self.get_password_seed(password)

        # Prepare data using custom structures
        if data_type == "TEXT":
            data_packet = f"TEXT::{data_content}"
        else:  # FILE
            # Read file and encode as base64
            with open(data_content, 'rb') as f:
                file_data = f.read()
            encoded_data = base64.b64encode(file_data).decode()
            # Use double colon to avoid filename conflicts
            data_packet = f"FILE::{filename}::{encoded_data}"

        # Calculate data hash for integrity check
        data_hash = hashlib.sha256(data_packet.encode()).hexdigest()

        # Create metadata with custom structure
        metadata = StegoMetadata()
        metadata.set_data_hash(data_hash)

        # Combine and encrypt
        full_data = metadata.to_string() + "|||" + data_packet
        encrypted_data = self.xor_crypt(full_data, password_hash)

        # Calculate capacity and check (include 32-bit/4-byte length header)
        capacity = self.calculate_capacity(input_image)
        required_capacity = len(encrypted_data) + 4  # +4 bytes for 32-bit length header

        if required_capacity > capacity:
            raise ValueError(
                f"Data too large for image.\n"
                f"Data size: {len(encrypted_data)} chars\n"
                f"Required (with header): {required_capacity} chars\n"
                f"Capacity: {capacity} chars\n"
                f"Try a larger image or smaller data."
            )

        # Encode into image with enhanced security
        output_path = self.lsb_encode_enhanced(input_image, encrypted_data, seed)

        return output_path

    def decode(self, input_image, password):
        """Decode data from image with enhanced security"""
        # Get password hash and seed
        password_hash = self.get_password_hash(password)
        seed = self.get_password_seed(password)

        # Extract data from image
        extracted_data = self.lsb_decode_enhanced(input_image, seed)

        if not extracted_data:
            # No data found - could be wrong password or no hidden data
            raise ValueError("No hidden data found or wrong password")

        # Decrypt
        try:
            decrypted_data = self.xor_crypt(extracted_data, password_hash)
        except Exception as e:
            raise ValueError(f"Decryption failed. Wrong password or corrupted data. Error: {e}")

        # Parse data
        if "|||" not in decrypted_data:
            raise ValueError("Invalid data format - wrong password or corrupted data")

        metadata_str, data_packet = decrypted_data.split("|||", 1)

        # Extract and verify data hash using custom structure
        metadata = StegoMetadata.from_string(metadata_str)
        stored_hash = metadata.data_hash

        # Calculate current hash
        current_hash = hashlib.sha256(data_packet.encode()).hexdigest()
        integrity_verified = stored_hash == current_hash

        # Parse data packet (using double colon separator)
        if data_packet.startswith("TEXT::"):
            # Text data
            message = data_packet[6:]  # Remove "TEXT::"
            return {
                "type": "TEXT",
                "data": message,
                "metadata": metadata.__dict__,  # Convert to dict for compatibility
                "integrity_verified": integrity_verified
            }

        elif data_packet.startswith("FILE::"):
            # File data - split on double colon
            parts = data_packet.split("::", 2)
            if len(parts) != 3:
                raise ValueError("Invalid file format")

            filename = parts[1]
            filedata = parts[2]

            # Decode base64
            try:
                file_data = base64.b64decode(filedata)
            except Exception as e:
                raise ValueError(f"Failed to decode file data: {e}")

            return {
                "type": "FILE",
                "filename": filename,
                "data": file_data,
                "metadata": metadata.__dict__,  # Convert to dict for compatibility
                "integrity_verified": integrity_verified
            }
        else:
            raise ValueError("Unknown data format")

    def lsb_encode_enhanced(self, image_path, data, seed):
        """Enhanced LSB encoding with random pixel scattering and length header"""
        try:
            # Open image
            with Image.open(image_path) as img:
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                # Get image dimensions
                width, height = img.size
                total_pixels = width * height

                # Convert data to binary using custom BitStream
                binary_stream = BitStream()
                binary_stream.write_string(data)
                binary_data_length = binary_stream.get_length()

                # Convert length to 32-bit binary
                length_binary = self.int_to_32bit_binary(binary_data_length)

                # Create full binary stream with length header
                full_binary_stream = BitStream()

                # Write length bits (32 bits)
                for bit_char in length_binary:
                    full_binary_stream.write_bit(int(bit_char))

                # Write data bits
                for i in range(binary_data_length):
                    bit = binary_stream.bits.get(i)
                    if bit is not None:
                        full_binary_stream.write_bit(bit)

                total_bits_needed = full_binary_stream.get_length()

                # Check capacity (in bits)
                total_capacity_bits = total_pixels * 3
                if total_bits_needed > total_capacity_bits:
                    raise ValueError(
                        f"Data too large for image. Need {total_bits_needed} bits, have {total_capacity_bits} bits")

                # Get deterministic random pixel order using custom structure
                pixel_indices = self.get_random_pixel_order(total_pixels, seed)

                # Get pixels
                pixels = list(img.getdata())

                # Create encoded pixels array
                encoded_pixels = PixelArray(len(pixels))
                for pixel in pixels:
                    encoded_pixels.append(pixel)

                # Encode bits
                bit_index = 0

                for i in range(len(pixel_indices)):
                    if bit_index >= total_bits_needed:
                        break

                    pixel_idx = pixel_indices.get(i)
                    if pixel_idx is None:
                        continue

                    r, g, b = pixels[pixel_idx]
                    new_colors = []

                    for color_value in (r, g, b):
                        if bit_index >= total_bits_needed:
                            new_colors.append(color_value)
                        else:
                            # Get bit from custom stream
                            bit = full_binary_stream.bits.get(bit_index)
                            if bit is not None:
                                # Clear LSB and set to our data bit
                                new_color = (color_value & ~1) | bit
                                new_colors.append(new_color)
                            else:
                                new_colors.append(color_value)
                            bit_index += 1

                    encoded_pixels.set(pixel_idx, tuple(new_colors))

                # Create new image
                encoded_img = Image.new('RGB', (width, height))

                # Convert custom PixelArray to list for PIL
                encoded_pixels_list = encoded_pixels.to_list()
                encoded_img.putdata(encoded_pixels_list)

                # Save with unique name
                base_name = os.path.splitext(os.path.basename(image_path))[0]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_name = f"encoded_{base_name}_{timestamp}.png"
                output_dir = os.path.dirname(image_path) or "."
                output_path = os.path.join(output_dir, output_name)

                # Use PNG for lossless compression
                encoded_img.save(output_path, 'PNG')

                # Close the new image
                encoded_img.close()

            return output_path

        except Exception as e:
            raise Exception(f"Encoding failed: {e}")

    def lsb_decode_enhanced(self, image_path, seed):
        """Enhanced LSB decoding with random pixel scattering and length header"""
        try:
            # Open image
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                width, height = img.size
                total_pixels = width * height
                total_capacity_bits = total_pixels * 3

                # Get deterministic random pixel order
                pixel_indices = self.get_random_pixel_order(total_pixels, seed)

                # Get pixels
                pixels = list(img.getdata())

                # Create custom BitStream to collect bits
                all_bits_stream = BitStream()

                # Extract ALL LSBs in the randomized order - BUT LIMIT IT!
                # Only extract up to the maximum possible bits
                max_bits_to_extract = min(len(pixel_indices) * 3, total_capacity_bits)
                bits_extracted = 0

                for i in range(len(pixel_indices)):
                    if bits_extracted >= max_bits_to_extract:
                        break

                    pixel_idx = pixel_indices.get(i)
                    if pixel_idx is None:
                        continue

                    r, g, b = pixels[pixel_idx]
                    all_bits_stream.write_bit(r & 1)
                    all_bits_stream.write_bit(g & 1)
                    all_bits_stream.write_bit(b & 1)
                    bits_extracted += 3

                # First 32 bits are the length header
                if all_bits_stream.get_length() < 32:
                    return None

                # Read length from first 32 bits
                length_binary_str = ""
                for i in range(32):
                    bit = all_bits_stream.bits.get(i)
                    if bit is not None:
                        length_binary_str += str(bit)

                data_length_bits = self.binary_to_int(length_binary_str)

                # ====== CRITICAL SAFETY CHECKS ======
                # Check 1: Data length must be positive
                if data_length_bits <= 0:
                    return None

                # Check 2: Data length cannot exceed total capacity minus header
                max_possible_bits = total_capacity_bits - 32
                if data_length_bits > max_possible_bits:
                    return None

                # Check 3: Data length must be reasonable (max 10MB = 80 million bits)
                if data_length_bits > 80000000:
                    return None

                # Check 4: Data length must be multiple of 8 (bytes)
                if data_length_bits % 8 != 0:
                    return None
                # ====== END SAFETY CHECKS ======

                # Extract data bits using custom BitStream
                data_bits_stream = BitStream()

                # Read data bits (starting from bit 32) - WITH LIMIT
                max_index = min(32 + data_length_bits, all_bits_stream.get_length())
                for i in range(32, max_index):
                    bit = all_bits_stream.bits.get(i)
                    if bit is not None:
                        data_bits_stream.write_bit(bit)

                # Convert binary to characters using custom stream
                extracted_chars = []

                # Reset read position
                data_bits_stream.reset()

                # Read bytes from the stream - WITH LIMIT
                expected_bytes = data_length_bits // 8
                max_bytes_to_read = min(expected_bytes, 10000000)  # Max 10MB

                for _ in range(max_bytes_to_read):
                    byte_val = data_bits_stream.read_byte()
                    if byte_val is None:
                        break
                    extracted_chars.append(chr(byte_val))

                extracted_data = ''.join(extracted_chars)

                # Verify extracted data length
                if len(extracted_data) != expected_bytes:
                    # If we didn't get all bytes, return None
                    return None

                return extracted_data

        except Exception as e:
            # Print error only for debugging
            # print(f"Decode error: {e}")
            return None

    def write_bit(self, bit_stream, bit):
        """Helper method to write a bit to BitStream"""
        bit_stream.bits.append(bit)

    def verify_image_has_data(self, image_path, password):
        """Quick check if image contains hidden data"""
        try:
            seed = self.get_password_seed(password)
            data = self.lsb_decode_enhanced(image_path, seed)
            return data is not None
        except:
            return False

    def get_image_info(self, image_path):
        """Get basic image information"""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                mode = img.mode
                format_type = img.format

                capacity = self.calculate_capacity(image_path)

                return {
                    "width": width,
                    "height": height,
                    "mode": mode,
                    "format": format_type,
                    "capacity_chars": capacity,
                    "capacity_bytes": capacity - 4  # Account for header
                }
        except Exception as e:
            return {"error": str(e)}