#!/usr/bin/env python3
"""Radix tree (compact trie / Patricia tree) — space-efficient prefix lookup.

One file. Zero deps. Does one thing well.

Compresses single-child chains into one node. O(k) lookup where k = key length.
Used in Linux kernel routing, Redis, IP routing tables.
"""
import sys

class RadixNode:
    __slots__ = ('prefix', 'children', 'value', 'is_end')
    def __init__(self, prefix="", value=None, is_end=False):
        self.prefix = prefix
        self.children = {}  # first char -> RadixNode
        self.value = value
        self.is_end = is_end

class RadixTree:
    def __init__(self):
        self.root = RadixNode()
        self.size = 0

    def insert(self, key, value=True):
        node = self.root
        remaining = key
        while remaining:
            first = remaining[0]
            if first not in node.children:
                node.children[first] = RadixNode(remaining, value, True)
                self.size += 1
                return
            child = node.children[first]
            # Find common prefix length
            common = 0
            while common < len(child.prefix) and common < len(remaining) and child.prefix[common] == remaining[common]:
                common += 1
            if common == len(child.prefix):
                # Child prefix fully consumed
                remaining = remaining[common:]
                if not remaining:
                    if not child.is_end:
                        self.size += 1
                    child.is_end = True
                    child.value = value
                    return
                node = child
            else:
                # Split
                split = RadixNode(child.prefix[:common])
                split.children[child.prefix[common]] = child
                child.prefix = child.prefix[common:]
                node.children[first] = split
                if common == len(remaining):
                    split.is_end = True
                    split.value = value
                    self.size += 1
                else:
                    new_leaf = RadixNode(remaining[common:], value, True)
                    split.children[remaining[common]] = new_leaf
                    self.size += 1
                return

    def get(self, key):
        node = self.root
        remaining = key
        while remaining:
            first = remaining[0]
            if first not in node.children:
                return None
            child = node.children[first]
            if not remaining.startswith(child.prefix):
                return None
            remaining = remaining[len(child.prefix):]
            if not remaining:
                return child.value if child.is_end else None
            node = child
        return node.value if node.is_end else None

    def __contains__(self, key):
        return self.get(key) is not None

    def prefix_search(self, prefix):
        """Find all keys with given prefix."""
        node = self.root
        remaining = prefix
        path = ""
        while remaining:
            first = remaining[0]
            if first not in node.children:
                return []
            child = node.children[first]
            if len(remaining) <= len(child.prefix):
                if child.prefix.startswith(remaining):
                    path += child.prefix
                    node = child
                    break
                return []
            if not remaining.startswith(child.prefix):
                return []
            path += child.prefix
            remaining = remaining[len(child.prefix):]
            node = child
        else:
            pass
        # Collect all keys under node
        results = []
        def collect(n, p):
            if n.is_end:
                results.append((p, n.value))
            for c in n.children.values():
                collect(c, p + c.prefix)
        collect(node, path)
        return results

    def __len__(self):
        return self.size

def _tree_str(node, prefix="", indent=""):
    lines = []
    label = f"'{node.prefix}'" if node.prefix else "(root)"
    val = f" = {node.value}" if node.is_end else ""
    lines.append(f"{indent}{label}{val}")
    children = list(node.children.values())
    for i, child in enumerate(children):
        connector = "└── " if i == len(children) - 1 else "├── "
        extension = "    " if i == len(children) - 1 else "│   "
        lines.extend(_tree_str(child, "", indent + connector))
    return lines

def main():
    tree = RadixTree()
    words = ["romane", "romanus", "romulus", "rubens", "ruber", "rubicon", "rubicundus"]
    for w in words:
        tree.insert(w, w)
    print(f"Radix Tree ({len(tree)} keys):\n")
    for line in _tree_str(tree.root):
        print(f"  {line}")
    # Lookups
    print(f"\n  get('romane'): {tree.get('romane')}")
    print(f"  get('rom'): {tree.get('rom')}")
    # Prefix search
    results = tree.prefix_search("rub")
    print(f"\n  prefix('rub'): {[k for k,v in results]}")
    results = tree.prefix_search("rom")
    print(f"  prefix('rom'): {[k for k,v in results]}")

if __name__ == "__main__":
    main()
