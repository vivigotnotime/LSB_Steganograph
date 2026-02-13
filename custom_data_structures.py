"""
Custom Data Structures for Steganography Tool
Replaces built-in Python data structures with user-defined ones
"""

from datetime import datetime


class StegoDataNode:
    """Node for linked list data structure"""

    def __init__(self, data=None):
        self.data = data
        self.next = None
        self.prev = None


class StegoLinkedList:
    """Custom linked list implementation for history tracking"""

    def __init__(self, max_size=50):
        self.head = None
        self.tail = None
        self.size = 0
        self.max_size = max_size

    def append(self, data):
        """Add data to the end of the list"""
        new_node = StegoDataNode(data)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1

        # Enforce max size (FIFO)
        if self.size > self.max_size:
            self.remove_first()

    def remove_first(self):
        """Remove first element (oldest)"""
        if self.head:
            self.head = self.head.next
            if self.head:
                self.head.prev = None
            self.size -= 1

    def clear(self):
        """Clear all elements"""
        self.head = None
        self.tail = None
        self.size = 0

    def to_list(self):
        """Convert to Python list for compatibility"""
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    def get_recent(self, count=20):
        """Get most recent entries"""
        result = []
        current = self.tail
        i = 0
        while current and i < count:
            result.insert(0, current.data)  # Insert at beginning to maintain order
            current = current.prev
            i += 1
        return result


class PixelArray:
    """Custom array-like structure for pixel data"""

    def __init__(self, capacity=0):
        self.data = [None] * capacity
        self.length = 0

    def resize(self, new_capacity):
        """Resize the array"""
        new_data = [None] * new_capacity
        for i in range(min(self.length, new_capacity)):
            new_data[i] = self.data[i]
        self.data = new_data
        self.length = min(self.length, new_capacity)

    def append(self, value):
        """Add value to the end"""
        if self.length >= len(self.data):
            self.resize(max(1, len(self.data) * 2))
        self.data[self.length] = value
        self.length += 1

    def get(self, index):
        """Get value at index"""
        if 0 <= index < self.length:
            return self.data[index]
        return None

    def set(self, index, value):
        """Set value at index"""
        if 0 <= index < self.length:
            self.data[index] = value
            return True
        return False

    def __len__(self):
        return self.length

    def to_list(self):
        """Convert to Python list"""
        return self.data[:self.length]


class BitStream:
    """Custom stream for bit-level operations"""

    def __init__(self):
        self.bits = PixelArray()  # Reusing PixelArray for bit storage
        self.position = 0

    def write_bit(self, bit):
        """Write a single bit to the stream"""
        self.bits.append(bit)

    def write_byte(self, byte_value):
        """Write a byte (8 bits) to the stream"""
        for i in range(7, -1, -1):
            bit = (byte_value >> i) & 1
            self.write_bit(bit)

    def write_string(self, text):
        """Write a string to the stream"""
        for char in text:
            self.write_byte(ord(char))

    def write_bits(self, bits_array):
        """Write multiple bits"""
        for bit in bits_array:
            self.write_bit(bit)

    def read_bit(self):
        """Read next bit"""
        if self.position < len(self.bits):
            bit = self.bits.get(self.position)
            self.position += 1
            return bit
        return None

    def read_byte(self):
        """Read next byte"""
        byte_value = 0
        for i in range(8):
            bit = self.read_bit()
            if bit is None:
                return None
            byte_value = (byte_value << 1) | bit
        return byte_value

    def read_string(self, length):
        """Read string of specified length"""
        chars = []
        for _ in range(length):
            byte_val = self.read_byte()
            if byte_val is None:
                break
            chars.append(chr(byte_val))
        return ''.join(chars)

    def reset(self):
        """Reset read position"""
        self.position = 0

    def get_length(self):
        """Get total bits in stream"""
        return len(self.bits)

    def to_binary_string(self):
        """Convert to binary string representation"""
        binary_str = ""
        for i in range(len(self.bits)):
            bit = self.bits.get(i)
            if bit is not None:
                binary_str += str(bit)
        return binary_str


class StegoMetadata:
    """Custom structure for metadata storage"""

    def __init__(self):
        self.version = "2.0"
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.encrypted = True
        self.data_hash = ""

    def set_data_hash(self, data_hash):
        """Set data hash"""
        self.data_hash = data_hash

    def to_string(self):
        """Convert to string format"""
        return f"version={self.version}|timestamp={self.timestamp}|encrypted={'YES' if self.encrypted else 'NO'}|data_hash={self.data_hash}"

    @staticmethod
    def from_string(metadata_str):
        """Create from string"""
        metadata = StegoMetadata()
        parts = metadata_str.split('|')
        for part in parts:
            if '=' in part:
                key, value = part.split('=', 1)
                if key == "version":
                    metadata.version = value
                elif key == "timestamp":
                    metadata.timestamp = value
                elif key == "encrypted":
                    metadata.encrypted = value == "YES"
                elif key == "data_hash":
                    metadata.data_hash = value
        return metadata