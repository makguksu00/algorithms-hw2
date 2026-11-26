from dataclasses import dataclass


def horner(key, capacity):
    result = 0
    for character in key:
        result = (31 * result + ord(character)) % capacity
    return result


@dataclass
class Node:
    key: str
    value: object
    next: "Node | None" = None


class HashTable:
    def __init__(self, capacity=16, max_load=1.0):
        if capacity < 1 or (max_load is not None and max_load <= 0):
            raise ValueError("테이블 크기와 임계 적재율은 양수여야 합니다.")
        self.buckets = [None] * capacity
        self.max_load = max_load
        self.size = 0

    @property
    def capacity(self):
        return len(self.buckets)

    @property
    def load_factor(self):
        return len(self) / self.capacity

    def __len__(self):
        return self.size

    def _search(self, key):
        node = self.buckets[horner(key, self.capacity)]
        compared = 0
        while node is not None:
            compared += 1
            if node.key == key:
                return node, compared
            node = node.next
        return None, compared

    def __contains__(self, key):
        return self._search(key)[0] is not None

    def find(self, key):
        node, compared = self._search(key)
        return (node.value if node else None), compared

    def get(self, key):
        return self.find(key)[0]

    def rows(self):
        for index, node in enumerate(self.buckets):
            while node is not None:
                yield index, node.key, node.value
                node = node.next

    def _insert(self, key, value):
        index = horner(key, self.capacity)
        self.buckets[index] = Node(key, value, self.buckets[index])

    def put(self, key, value):
        existing, _ = self._search(key)
        if existing is not None:
            existing.value = value
            return
        if self.max_load is not None and (self.size + 1) / self.capacity > self.max_load:
            entries = list(self.rows())
            self.buckets = [None] * (self.capacity * 2)
            for _, old_key, old_value in entries:
                self._insert(old_key, old_value)
        self._insert(key, value)
        self.size += 1
