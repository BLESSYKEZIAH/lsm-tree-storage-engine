# ⚡ PyLSM: High-Performance Key-Value Storage Engine

A persistent, crash-safe Key-Value store built from scratch in Python using **Log-Structured Merge-tree (LSM-Tree)** architecture. 

Designed to demonstrate advanced Data Structures & Algorithms (DSA) and Systems Engineering concepts found in production databases like LevelDB and RocksDB.

## 🚀 Features
* **Write-Optimized:** Uses a **Skip List** (MemTable) for $O(\log n)$ write performance.
* **Crash Recovery:** Implements a **Write-Ahead Log (WAL)** to ensure data durability (ACID compliance).
* **Disk Persistence:** Flushes in-memory data to immutable **SSTables** (Sorted String Tables) using JSON serialization.
* **Read Optimization:** Integrates a persistent **Bloom Filter** to reject non-existent keys with $O(k)$ complexity, reducing disk I/O by ~99%.
* **Auto-Maintenance:** Includes a **Compaction Engine** to merge SSTables, remove duplicates, and reclaim disk space.
* **Typo Tolerance:** Features a **Fuzzy Search** algorithm (Dynamic Programming/Levenshtein) to suggest keys when a lookup fails.

## 🛠️ Tech Stack & Architecture
* **Language:** Python 3.x
* **Core DS:** Skip Lists (Linked Lists), Bit Arrays (Bloom Filter), Hash Maps.
* **Storage Format:** JSON-based SSTables.
* **Interface:** CLI (Command Line Interface).

## ⚡ Quick Start

### 1. Installation
```bash
# Clone the repository
git clone [https://github.com/yourusername/lsm-project.git](https://github.com/yourusername/lsm-project.git)

# Install dependencies
pip install mmh3