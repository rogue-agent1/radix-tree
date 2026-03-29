#!/usr/bin/env python3
"""Radix tree — compressed trie for memory-efficient string storage."""
import sys

class RadixNode:
    def __init__(self, label="", end=False):
        self.label, self.end = label, end; self.children = {}

class RadixTree:
    def __init__(self): self.root = RadixNode()
    def insert(self, word):
        n = self.root; i = 0
        while i < len(word):
            found = False
            for k, child in n.children.items():
                prefix_len = 0
                while prefix_len < len(k) and i + prefix_len < len(word) and k[prefix_len] == word[i+prefix_len]:
                    prefix_len += 1
                if prefix_len == 0: continue
                if prefix_len == len(k):
                    n = child; i += prefix_len; found = True; break
                # Split
                new_mid = RadixNode(k[:prefix_len])
                child.label = k[prefix_len:]
                new_mid.children[k[prefix_len:]] = child
                del n.children[k]; n.children[k[:prefix_len]] = new_mid
                rest = word[i+prefix_len:]
                if rest:
                    new_leaf = RadixNode(rest, True)
                    new_mid.children[rest] = new_leaf
                else: new_mid.end = True
                return
            if not found:
                n.children[word[i:]] = RadixNode(word[i:], True); return
        n.end = True
    def search(self, word):
        n = self.root; i = 0
        while i < len(word):
            found = False
            for k, child in n.children.items():
                if word[i:i+len(k)] == k:
                    n = child; i += len(k); found = True; break
            if not found: return False
        return n.end
    def words(self):
        res = []; self._collect(self.root, "", res); return res
    def _collect(self, n, prefix, res):
        if n.end: res.append(prefix)
        for k, child in sorted(n.children.items()): self._collect(child, prefix+k, res)

def main():
    rt = RadixTree()
    for w in ["test","testing","tester","team","toast"]: rt.insert(w)
    print(f"Words: {rt.words()}")
    print(f"search 'test': {rt.search('test')}, 'tea': {rt.search('tea')}")

if __name__ == "__main__": main()
