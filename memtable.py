import random

# A Node in the Linked List
class Node:
    def __init__(self, key, value, level):
        self.key = key
        self.value = value
        # 'forward' is an Array of pointers to the next nodes at different levels
        # forward[0] is the standard "next" pointer in a singly linked list
        self.forward = [None] * (level + 1)

class SkipListMemTable:
    def __init__(self, max_level=4, p=0.5):
        self.MAX_LEVEL = max_level
        self.P = p
        # Head node is a dummy node that starts the Linked Lists
        self.head = Node(None, None, self.MAX_LEVEL)
        self.level = 0
        self.size_bytes = 0 # Track size for flushing

    def random_level(self):
        """Randomly determines how high a node climbs in the layers."""
        lvl = 0
        while random.random() < self.P and lvl < self.MAX_LEVEL:
            lvl += 1
        return lvl

    def put(self, key, value):
        update = [None] * (self.MAX_LEVEL + 1)
        current = self.head

        # 1. Search: Traverse the Linked Lists from top to bottom
        for i in range(self.level, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
            update[i] = current

        # 2. Update if key exists, otherwise insert new node
        current = current.forward[0]
        if current and current.key == key:
            current.value = value # Update existing
            return

        # 3. Create new Node
        lvl = self.random_level()
        if lvl > self.level:
            for i in range(self.level + 1, lvl + 1):
                update[i] = self.head
            self.level = lvl

        new_node = Node(key, value, lvl)
        
        # 4. Link the new node (Standard Linked List Insertion logic)
        for i in range(lvl + 1):
            new_node.forward[i] = update[i].forward[i]
            update[i].forward[i] = new_node
            
        self.size_bytes += len(str(key)) + len(str(value))

        # Add this inside the SkipListMemTable class
    def traverse(self):
        """
        Yields all key-value pairs in sorted order.
        Used for flushing data to disk (SSTable).
        """
        current = self.head.forward[0] # Level 0 contains all nodes
        while current:
            yield current.key, current.value
            current = current.forward[0]

    def get(self, key):
        current = self.head
        # Traverse down the layers
        for i in range(self.level, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
        
        current = current.forward[0]
        if current and current.key == key:
            return current.value
        return None

    def display(self):
        """Visualizes the Linked List structure for debugging."""
        print("\n--- MemTable (Skip List) Structure ---")
        for i in range(self.level, -1, -1):
            node = self.head.forward[i]
            print(f"Level {i}: ", end=" ")
            while node:
                print(f"[{node.key}:{node.value}]", end=" -> ")
                node = node.forward[i]
            print("None")