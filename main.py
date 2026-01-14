from bloom_filter import BloomFilter
from memtable import SkipListMemTable
from utils import find_closest_key
from wal import WriteAheadLog
from sstable import SSTableManager  # <--- NEW IMPORT

class KVStore:
    def __init__(self):
        print("[INIT] Starting Storage Engine...")
        self.memtable = SkipListMemTable()
        self.bloom = BloomFilter(1000, 0.01)
        self.wal = WriteAheadLog()
        self.sst = SSTableManager() # <--- NEW MANAGER
        
        # Recovery
        self._recover_from_wal()

    def _recover_from_wal(self):
        entries = self.wal.load_entries()
        for k, v in entries:
            self.memtable.put(k, v)
            self.bloom.add(k)
        print(f"[RECOVERY] {len(entries)} records recovered.")

    def put(self, key, value):
        self.wal.append(key, value)
        self.memtable.put(key, value)
        self.bloom.add(key)
        
        # EXPERT RULE: If MemTable gets too big, we should flush automatically.
        # For this demo, we will force flush manually via CLI command.

    def get(self, key):
        # 1. Check MemTable (Fastest)
        val = self.memtable.get(key)
        if val: return val

        # 2. Check Bloom Filter (Optimization) <--- NEW
        if not self.bloom.check(key):
            print(f"🚫 Bloom Filter says: '{key}' definitely does not exist.")
            return None

        # 3. Check Disk (SSTables)
        print(f"🔎 Key '{key}' not in RAM. Searching Disk (SSTables)...")
        disk_val = self.sst.search(key)
        if disk_val:
            return disk_val

        # 4. Fail -> Suggest
        print(f"⚠️  Key '{key}' not found anywhere.")
        return None

    def flush(self):
        """Manually triggers a move from RAM -> Disk"""
        print("[FLUSH] Moving data to SSTable...")
        self.sst.create_sstable(self.memtable)
        
        # Save Bloom Filter (So we remember these keys after restart)
        self.bloom.save_to_disk() # <--- NEW LINE
        
        # Clear Memory & Log
        self.memtable = SkipListMemTable()
        self.wal.clear()
        print("[FLUSH] RAM cleared. WAL truncated. Bloom Filter saved.")

    def scan(self):
        self.memtable.display()

# --- Command Line Interface (CLI) ---
def start_cli():
    db = KVStore()
    
    print("\n" + "="*40)
    print("   EXPERT LEVEL KEY-VALUE STORE CLI")
    print("   Type 'exit' to quit")
    print("="*40 + "\n")

    while True:
        try:
            user_input = input("db > ").strip().split()
            if not user_input: continue
            
            command = user_input[0].lower()

            if command == "put":
                if len(user_input) < 3:
                    print("Usage: put <key> <value>")
                    continue
                key = user_input[1]
                val = " ".join(user_input[2:])
                db.put(key, val)

            elif command == "get":
                if len(user_input) < 2:
                    print("Usage: get <key>")
                    continue
                key = user_input[1]
                result = db.get(key)
                if result:
                    print(f"👉 Found: {result}")

            elif command == "flush":
                db.flush()

            # --- ADD THIS BLOCK ---
            elif command == "compact":
                db.sst.compact()
            # ----------------------

            elif command == "scan":
                db.scan()

            elif command == "exit":
                print("Shutting down engine...")
                break
            
            else:
                print("Unknown command. Try: put, get, scan, exit")

        except KeyboardInterrupt:
            print("\nShutting down...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    start_cli()