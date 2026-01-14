import os

class WriteAheadLog:
    def __init__(self, filename="wal.log"):
        self.filename = filename
        self.file = open(self.filename, "a")  # Open in append mode

    def append(self, key, value):
        """
        Writes the Key-Value pair to the disk immediately.
        Format: key:value\n
        """
        entry = f"{key}:{value}\n"
        self.file.write(entry)
        self.file.flush()        # Force Python to clear buffer
        os.fsync(self.file.fileno()) # Force OS to write to physical disk (Critical!)

    def load_entries(self):
        """
        Reads all entries from the log to recover data.
        Returns a list of (key, value) tuples.
        """
        data = []
        if not os.path.exists(self.filename):
            return data

        with open(self.filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line: continue
                
                # Simple parsing (assuming no ':' in keys for this MVP)
                # In production, we would use binary length prefixing
                if ":" in line:
                    key, value = line.split(":", 1)
                    data.append((key, value))
        return data

    def clear(self):
        """Clears the WAL (used after flushing to SSTable - Level 2)"""
        self.file.close()
        open(self.filename, 'w').close() # Wipe file
        self.file = open(self.filename, "a")