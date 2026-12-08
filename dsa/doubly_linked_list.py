"""Doubly Linked List implementation for Deal Browsing History (CLO4).

Powers O(1) browser-style Back (current.prev) and Forward (current.next)
navigation as users inspect clearance deals in ExpiryRadar, including O(1)
forward-branch truncation when inspecting a new deal from mid-history.
"""

from __future__ import annotations

from dsa.models import Deal


class DLLNode:
    """Explicit Doubly Linked List node with prev and next pointers."""

    __slots__ = ("deal", "prev", "next")

    def __init__(
        self,
        deal: Deal,
        prev_node: DLLNode | None = None,
        next_node: DLLNode | None = None,
    ) -> None:
        self.deal: Deal = deal
        self.prev: DLLNode | None = prev_node
        self.next: DLLNode | None = next_node


class BrowsingHistory:
    """Cursor-tracked Doubly Linked List recording inspected clearance deals.

    Maintains head, tail, and current cursor pointers so Back/Forward stepping
    and appending new visits execute in O(1) pointer operations.
    """

    def __init__(self, max_capacity: int = 50) -> None:
        if max_capacity <= 0:
            raise ValueError("max_capacity must be positive")
        self.head: DLLNode | None = None
        self.tail: DLLNode | None = None
        self.current: DLLNode | None = None
        self.size: int = 0
        self.max_capacity: int = max_capacity

    def __len__(self) -> int:
        """Return number of entries in history. Time: O(1), Space: O(1)."""
        return self.size

    def is_empty(self) -> bool:
        """Return True if no deals have been inspected yet. Time: O(1)."""
        return self.head is None

    def current_deal(self) -> Deal | None:
        """Return the Deal at the current cursor position. Time: O(1)."""
        return self.current.deal if self.current is not None else None

    def can_go_back(self) -> bool:
        """Return True if a previous deal exists behind the cursor. Time: O(1)."""
        return self.current is not None and self.current.prev is not None

    def can_go_forward(self) -> bool:
        """Return True if a forward deal exists ahead of the cursor. Time: O(1)."""
        return self.current is not None and self.current.next is not None

    def visit(self, deal: Deal) -> tuple[int, int]:
        """Record a deal inspection at the cursor position.

        Behavior:
        - If current already points to deal.deal_id, performs no mutation.
        - If current is mid-history (current is not tail), severs the forward
          branch (just like a web browser) before appending the new node.
        - If history exceeds max_capacity, evicts the oldest head node in O(1).

        Time Complexity: O(1) for pointer linking (O(f) only to count f truncated
            forward nodes for telemetry).
        Space Complexity: O(1).

        Returns:
            Tuple of (pointer_updates, truncated_forward_nodes).
        """
        if self.current is not None and self.current.deal.deal_id == deal.deal_id:
            return 0, 0

        new_node = DLLNode(deal)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            self.size = 1
            return 3, 0

        pointer_updates = 0
        truncated_count = 0

        assert self.current is not None
        if self.current is not self.tail:
            # Count and sever forward branch ahead of current cursor
            forward_curr = self.current.next
            while forward_curr is not None:
                truncated_count += 1
                next_forward = forward_curr.next
                forward_curr.prev = None
                forward_curr.next = None
                forward_curr = next_forward

            self.current.next = None
            self.tail = self.current
            self.size -= truncated_count
            pointer_updates += 2

        # Append new_node after tail in O(1)
        assert self.tail is not None
        new_node.prev = self.tail
        self.tail.next = new_node
        self.tail = new_node
        self.current = new_node
        self.size += 1
        pointer_updates += 4

        # Enforce max_capacity by evicting oldest head in O(1)
        if self.size > self.max_capacity and self.head is not None and self.head is not self.current:
            old_head = self.head
            self.head = old_head.next
            if self.head is not None:
                self.head.prev = None
            old_head.next = None
            self.size -= 1
            pointer_updates += 2

        return pointer_updates, truncated_count

    def go_back(self) -> tuple[Deal | None, int]:
        """Step one node backward via current.prev.

        Time Complexity: O(1)
        Space Complexity: O(1)

        Returns:
            Tuple of (previous_deal_or_none, pointer_hops).
        """
        if not self.can_go_back():
            return None, 0
        assert self.current is not None and self.current.prev is not None
        self.current = self.current.prev
        return self.current.deal, 1

    def go_forward(self) -> tuple[Deal | None, int]:
        """Step one node forward via current.next.

        Time Complexity: O(1)
        Space Complexity: O(1)

        Returns:
            Tuple of (next_deal_or_none, pointer_hops).
        """
        if not self.can_go_forward():
            return None, 0
        assert self.current is not None and self.current.next is not None
        self.current = self.current.next
        return self.current.deal, 1

    def clear(self) -> None:
        """Reset history to empty state. Time: O(1), Space: O(1)."""
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def to_annotated_list(self) -> list[tuple[Deal, bool]]:
        """Export history from head to tail with a flag marking the current cursor.

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        result: list[tuple[Deal, bool]] = []
        curr = self.head
        while curr is not None:
            result.append((curr.deal, curr is self.current))
            curr = curr.next
        return result
