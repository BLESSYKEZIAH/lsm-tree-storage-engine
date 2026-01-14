import time
import random
import os
import shutil
from main import KVStore

def run_benchmark():
    print("\n" + "="*50)
    print("   🚀 LSM-TREE STORAGE ENGINE BENCHMARK")
    print("="*50)

    # 1. Setup: Clean Start (Delete old data for fair test)
    if os.path.exists("data"):
        shutil.rmtree("data")
    if os.path.exists("wal.log"):
        os.remove("wal.log")
    if os.path.exists("bloom_filter.json"):
        os.remove("bloom_filter.json")
    
    db = KVStore()
    
    # 2. WRITE TEST
    NUM_RECORDS = 10000
    print(f"\n[BENCHMARK] 📝 Writing {NUM_RECORDS} keys...")
    
    start_time = time.time()
    for i in range(NUM_RECORDS):
        key = f"user:{i}"
        value = f"data_value_{random.randint(1, 1000)}"
        db.put(key, value)
    
    end_time = time.time()
    duration = end_time - start_time
    write_throughput = NUM_RECORDS / duration
    
    print(f"✅ Write Time: {duration:.2f} seconds")
    print(f"⚡ Write Throughput: {int(write_throughput)} ops/sec")

    # 3. FLUSH & COMPACT TEST
    print("\n[BENCHMARK] 💾 Flushing & Compacting...")
    start_flush = time.time()
    db.flush()
    db.sst.compact()
    print(f"✅ Flush/Compact Time: {time.time() - start_flush:.2f} seconds")

    # 4. READ TEST (Mixed RAM/Disk)
    print(f"\n[BENCHMARK] 🔍 Reading {NUM_RECORDS} keys...")
    start_read = time.time()
    hits = 0
    
    for i in range(NUM_RECORDS):
        key = f"user:{i}"
        val = db.get(key)
        if val: hits += 1
        
    end_read = time.time()
    read_throughput = NUM_RECORDS / (end_read - start_read)
    
    print(f"✅ Read Time: {end_read - start_read:.2f} seconds")
    print(f"⚡ Read Throughput: {int(read_throughput)} ops/sec")
    print(f"🎯 Accuracy: {hits}/{NUM_RECORDS} keys found")

    print("\n" + "="*50)
    print("   🏆 BENCHMARK COMPLETE")
    print("="*50)

if __name__ == "__main__":
    run_benchmark()