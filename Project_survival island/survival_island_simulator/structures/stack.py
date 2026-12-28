"""Implementasi Stack manual (LIFO) untuk fitur undo."""

from __future__ import annotations

from typing import Any, Optional

from .exceptions import EmptyStructureError


class StackNode:
    """Satu simpul pada Stack."""

    __slots__ = ("data", "next")

    def __init__(self, data: Any, next_node: Optional["StackNode"] = None) -> None:
        self.data = data
        self.next = next_node


class ActionStack:
    """Stack berbasis linked node untuk menyimpan tindakan yang dapat di-undo."""

    def __init__(self) -> None:
        self.top: Optional[StackNode] = None
        self._size: int = 0

    def push(self, action: Any) -> None:
        """Mendorong tindakan ke atas Stack."""
        self.top = StackNode(action, self.top)
        self._size += 1

    def pop(self) -> Any:
        """Mengambil dan menghapus elemen teratas."""
        if self.is_empty():
            raise EmptyStructureError("Stack undo")
        assert self.top is not None
        data = self.top.data
        self.top = self.top.next
        self._size -= 1
        return data

    def peek(self) -> Any:
        """Melihat elemen teratas tanpa menghapusnya."""
        if self.is_empty():
            raise EmptyStructureError("Stack undo")
        assert self.top is not None
        return self.top.data

    def is_empty(self) -> bool:
        return self.top is None

    def size(self) -> int:
        return self._size

    def clear(self) -> None:
        self.top = None
        self._size = 0
