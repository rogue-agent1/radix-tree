#!/usr/bin/env python3
"""Radix Tree - Compressed trie with shared prefixes for space efficiency."""
import sys

class RadixNode:
    def __init__(self, prefix="", value=None):
        self.prefix = prefix; self.value = value; self.children = {}; self.is_end = False

class RadixTree:
    def __init__(self): self.root = RadixNode(); self.size = 0
    def insert(self, key, value=None):
        node = self.root; i = 0
        while i < len(key):
            found = False
            for edge, child in node.children.items():
                common = 0
                while common < len(edge) and i + common < len(key) and edge[common] == key[i + common]:
                    common += 1
                if common == 0: continue
                if common == len(edge):
                    node = child; i += common; found = True; break
                # Split
                new_node = RadixNode(edge[:common])
                child.prefix = edge[common:]
                new_node.children[edge[common:]] = child
                del node.children[edge]
                node.children[edge[:common]] = new_node
                if i + common == len(key):
                    new_node.is_end = True; new_node.value = value
                else:
                    rest = key[i + common:]
                    leaf = RadixNode(rest, value); leaf.is_end = True
                    new_node.children[rest] = leaf
                self.size += 1; return
            if not found:
                rest = key[i:]
                leaf = RadixNode(rest, value); leaf.is_end = True
                node.children[rest] = leaf; self.size += 1; return
        node.is_end = True; node.value = value; self.size += 1
    def search(self, key):
        node = self.root; i = 0
        while i < len(key):
            found = False
            for edge, child in node.children.items():
                if key[i:].startswith(edge):
                    node = child; i += len(edge); found = True; break
            if not found: return None
        return node.value if node.is_end else None
    def _dump(self, node, indent=0):
        for edge, child in sorted(node.children.items()):
            end = " *" if child.is_end else ""
            print(f"{'  '*indent}[{edge}]{end}")
            self._dump(child, indent + 1)
    def dump(self): print("Root:"); self._dump(self.root)

def main():
    rt = RadixTree()
    words = ["romane", "romanus", "romulus", "rubens", "ruber", "rubicon", "rubicundus"]
    for w in words: rt.insert(w, w.upper())
    print(f"=== Radix Tree ({rt.size} keys) ===\n")
    rt.dump()
    print()
    for q in ["romane", "rom", "rubicon", "ruby"]:
        print(f"  Search '{q}': {rt.search(q) or 'not found'}")

if __name__ == "__main__":
    main()
