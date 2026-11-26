from .hash_table import Node, horner


class ProbingTable:
    def __init__(self, capacity=16, max_load=0.75):
        if capacity < 1 or (max_load is not None and not 0 < max_load <= 1):
            raise ValueError("테이블 크기는 양수, 임계 적재율은 0 초과 1 이하여야 합니다.")
        self.slots = [None] * capacity
        self.max_load = max_load
        self.size = 0

    @property
    def capacity(self):
        return len(self.slots)

    @property
    def load_factor(self):
        return len(self) / self.capacity

    def __len__(self):
        return self.size

    def _locate(self, key):
        home = horner(key, self.capacity)
        for offset in range(self.capacity):
            index = (home + offset) % self.capacity
            entry = self.slots[index]
            if entry is None or entry.key == key:
                return index, offset + 1
        return None, self.capacity

    def __contains__(self, key):
        index, _ = self._locate(key)
        return index is not None and self.slots[index] is not None

    def find(self, key):
        index, visited = self._locate(key)
        if index is None or self.slots[index] is None:
            return None, visited
        return self.slots[index].value, visited

    def get(self, key):
        return self.find(key)[0]

    def rows(self):
        for index, entry in enumerate(self.slots):
            if entry is not None:
                yield index, entry.key, entry.value

    def put(self, key, value):
        index, _ = self._locate(key)
        if index is not None and self.slots[index] is not None:
            self.slots[index].value = value
            return
        if self.max_load is not None and (self.size + 1) / self.capacity > self.max_load:
            entries = list(self.rows())
            self.slots = [None] * (self.capacity * 2)
            for _, old_key, old_value in entries:
                new_index, _ = self._locate(old_key)
                self.slots[new_index] = Node(old_key, old_value)
            index, _ = self._locate(key)
        if index is None:
            raise OverflowError("선형 탐지 테이블이 가득 찼습니다.")
        self.slots[index] = Node(key, value)
        self.size += 1
