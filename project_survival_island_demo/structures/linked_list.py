"""Implementasi Single Linked List manual untuk riwayat aktivitas."""

from __future__ import annotations

from datetime import datetime
from typing import Iterator, Optional


class ActivityNode:
    """Satu simpul pada Single Linked List riwayat aktivitas."""

    __slots__ = ("activity", "timestamp", "next")

    def __init__(
        self,
        activity: str,
        timestamp: str,
        next_node: Optional["ActivityNode"] = None,
    ) -> None:
        self.activity = activity
        self.timestamp = timestamp
        self.next = next_node


class ActivityHistory:
    """Single Linked List yang menyimpan aktivitas dari paling lama ke terbaru."""

    def __init__(self) -> None:
        self.head: Optional[ActivityNode] = None
        self.tail: Optional[ActivityNode] = None
        self.length: int = 0

    def append_activity(self, activity: str, timestamp: Optional[str] = None) -> ActivityNode:
        """Menambahkan satu aktivitas baru di akhir linked list."""
        if not activity or not activity.strip():
            raise ValueError("Aktivitas tidak boleh kosong.")

        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S")

        node = ActivityNode(activity.strip(), timestamp)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            assert self.tail is not None
            self.tail.next = node
            self.tail = node
        self.length += 1
        return node

    def traverse(self) -> Iterator[ActivityNode]:
        """Menelusuri seluruh node dari head sampai tail."""
        current = self.head
        while current is not None:
            yield current
            current = current.next

    def display_history(self) -> list[dict]:
        """Mengembalikan daftar aktivitas berurutan untuk ditampilkan."""
        return [
            {"number": index, "activity": node.activity, "timestamp": node.timestamp}
            for index, node in enumerate(self.traverse(), start=1)
        ]

    def size(self) -> int:
        return self.length

    def is_empty(self) -> bool:
        return self.head is None

    def clear(self) -> None:
        self.head = None
        self.tail = None
        self.length = 0
