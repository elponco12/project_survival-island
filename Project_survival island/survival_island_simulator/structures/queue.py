"""Implementasi Queue manual (FIFO) untuk antrean crafting dan BFS."""

from __future__ import annotations

from typing import Any, Optional

from .exceptions import EmptyStructureError


class QueueNode:
    """Satu simpul pada Queue."""

    __slots__ = ("data", "next")

    def __init__(self, data: Any, next_node: Optional["QueueNode"] = None) -> None:
        self.data = data
        self.next = next_node


class Queue:
    """Queue berbasis linked node dengan operasi enqueue/dequeue."""

    def __init__(self) -> None:
        self.front: Optional[QueueNode] = None
        self.rear: Optional[QueueNode] = None
        self._size: int = 0

    def enqueue(self, data: Any) -> None:
        """Menambahkan elemen di belakang antrean."""
        node = QueueNode(data)
        if self.rear is None:
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self._size += 1

    def dequeue(self) -> Any:
        """Mengambil dan menghapus elemen terdepan."""
        if self.is_empty():
            raise EmptyStructureError("Queue")
        assert self.front is not None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return data

    def front_value(self) -> Any:
        """Melihat elemen terdepan tanpa menghapusnya."""
        if self.is_empty():
            raise EmptyStructureError("Queue")
        assert self.front is not None
        return self.front.data

    def is_empty(self) -> bool:
        return self.front is None

    def size(self) -> int:
        return self._size

    def to_list(self) -> list:
        """Menyalin isi antrean menjadi list sesuai urutan FIFO."""
        result = []
        current = self.front
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def clear(self) -> None:
        self.front = None
        self.rear = None
        self._size = 0


class CraftQueue(Queue):
    """Queue khusus untuk permintaan crafting."""
