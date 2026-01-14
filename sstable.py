import os
import time
time.sleep(0.1)
import json  # <--- using JSON handles colons inside keys perfectly

class SSTableManager:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        self.sstables = [] 
        self._load_existing_sstables()

    def compact(self):
        """
        Merges all existing SSTables into a single large one.
        Removes duplicates (keeps the latest value).
        """
        if not self.sstables:
            print("⚠️  No SSTables to compact.")
            return

        print(f"[COMPACTION] 🔨 Merging {len(self.sstables)} files...")
        
        # 1. Read ALL data into memory (using a Dict to deduplicate automatically)
        # In a real DB, we would use K-Way Merge Sort to avoid loading everything.
        # But for this project, a Dict is perfect proof of concept.
        all_data = {}
        
        # We read from OLDEST to NEWEST so that newer keys overwrite older ones
        for filename in reversed(self.sstables):
            filepath = os.path.join(self.data_dir, filename)
            try:
                with open(filepath, "r") as f:
                    for line in f:
                        record = json.loads(line)
                        all_data[record["k"]] = record["v"] # Overwrite with newer
            except:
                continue

        # 2. Write the clean, merged data to a new file
        new_filename = f"{int(time.time())}_compacted.db"
        new_filepath = os.path.join(self.data_dir, new_filename)
        
        with open(new_filepath, "w") as f:
            for key, value in sorted(all_data.items()): # Sort keys for binary search potential
                f.write(json.dumps({"k": key, "v": value}) + "\n")
        
        print(f"[COMPACTION] ✅ Created merged file: {new_filename}")

        # 3. DELETE the old files
        for filename in self.sstables:
            old_path = os.path.join(self.data_dir, filename)
            os.remove(old_path)
            print(f"[COMPACTION] 🗑️  Deleted old file: {filename}")
        
        # 4. Update the internal list
        self.sstables = [new_filename]

    def _load_existing_sstables(self):
        files = [f for f in os.listdir(self.data_dir) if f.endswith(".db")]
        files.sort(reverse=True)
        self.sstables = files

    def create_sstable(self, memtable):
        if not memtable.head.forward[0]:
            print("⚠️  MemTable is empty, skipping flush.")
            return

        filename = f"{int(time.time())}_sstable.db"
        filepath = os.path.join(self.data_dir, filename)

        # Write as JSON Lines
        with open(filepath, "w") as f:
            for key, value in memtable.traverse():
                record = {"k": key, "v": value}
                f.write(json.dumps(record) + "\n")
        
        self.sstables.insert(0, filename) 
        print(f"[DISK] 💾 Flushed MemTable to {filename}")

    def search(self, key):
        # Search newest files first
        for filename in self.sstables:
            filepath = os.path.join(self.data_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:

                    for line in f:
                        # Parse JSON line safely
                        data = json.loads(line)
                        if data["k"] == key:
                            return data["v"] # Found it!
            except FileNotFoundError:
                continue
        return None