import math
import mmh3
import json
import os

class BloomFilter:
    def __init__(self, capacity=1000, error_rate=0.01, filename="bloom_filter.json"):
        self.filename = filename
        self.capacity = capacity
        self.error_rate = error_rate
        self.bit_size = int(-(capacity * math.log(error_rate)) / (math.log(2)**2))
        self.hash_count = int((self.bit_size / capacity) * math.log(2))
        self.bit_array = [0] * self.bit_size
        
        # Try to load existing filter from disk
        self.load_from_disk()

    def add(self, item):
        for i in range(self.hash_count):
            digest = mmh3.hash(str(item), i) % self.bit_size
            self.bit_array[digest] = 1

    def check(self, item):
        for i in range(self.hash_count):
            digest = mmh3.hash(str(item), i) % self.bit_size
            if self.bit_array[digest] == 0:
                return False 
        return True

    def save_to_disk(self):
        """Saves the bit array to a file so we don't lose it on restart."""
        data = {
            "size": self.bit_size,
            "bits": self.bit_array
        }
        with open(self.filename, "w") as f:
            json.dump(data, f)
        # print("[BLOOM] 🧠 Memory saved to disk.")

    def load_from_disk(self):
        """Loads the bit array if it exists."""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r") as f:
                    data = json.load(f)
                    if data["size"] == self.bit_size:
                        self.bit_array = data["bits"]
                        print("[BLOOM] 🧠 Loaded existing memory from disk.")
            except:
                print("[BLOOM] ⚠️  Could not load existing filter. Starting fresh.")

# --- Quick Test ---
if __name__ == "__main__":
    bf = BloomFilter(capacity=100)
    bf.add("user_123")
    print(f"Exists 'user_123'? {bf.check('user_123')}")  # True
    print(f"Exists 'user_999'? {bf.check('user_999')}")  # False