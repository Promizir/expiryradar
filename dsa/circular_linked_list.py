"""Circular Linked List implementation for the < 1h Urgent Flash Ticker (CLO4).

Holds clearance deals with 0.0 < hours_until_expiry <= 1.0 in a closed ring
where self.tail.next is strictly self.head. Advancing the ticker steps
self.current = self.current.next in O(1) time with natural wrap-around and
zero modulo arithmetic.
"""

from __future__ import annotations

from dsa.models import Deal


class CLLNode:
    """Explicit Circular Linked List node with a next pointer."""

    __slots__ = ("deal", "next")

    def __init__(self, deal: Deal, next_node: CLLNode | None = None) -> None:
        self.deal: Deal = deal
        self.next: CLLNode | None = next_node


class UrgentAlertTicker:
    """Circular Linked List cycling through flash deals expiring within 1 hour.

    Invariant:
        When size == 0: head is None, tail is None, current is None.
        When size >= 1: tail.next is head (for size == 1, head.next is head).
    """

    def __init__(self) -> None:
        self.head: CLLNode | None = None
        self.tail: CLLNode | None = None
        self.current: CLLNode | None = None
        self.size: int = 0

    def __len__(self) -> int:
        """Return number of urgent deals currently in the circular ring. O(1)."""
        return self.size

    def is_empty(self) -> bool:
        """Return True if no deals are currently in the urgent ring. O(1)."""
        return self.size == 0

    def current_deal(self) -> Deal | None:
        """Return the urgent deal currently spotlighted by the ticker cursor. O(1)."""
        return self.current.deal if self.current is not None else None

    def contains_id(self, deal_id: int) -> bool:
        """Check whether deal_id is already in the circular ring.

        Time Complexity: O(n) bounded by self.size (avoids infinite loop).
        Space Complexity: O(1)
        """
        if self.head is None:
            return False
        curr = self.head
        steps = 0
        while curr is not None and steps < self.size:
            if curr.deal.deal_id == deal_id:
                return True
            curr = curr.next
            steps += 1
        return False

    def insert_urgent(self, deal: Deal) -> int:
        """Insert a qualifying urgent deal (0 < hours <= 1.0) at the tail of the ring.

        Time Complexity: O(n) for duplicate check + O(1) circular tail linking.
        Space Complexity: O(1)

        Returns:
            Number of pointer relinks performed (0 if deal does not qualify or is duplicate).
        """
        if not deal.is_urgent or self.contains_id(deal.deal_id):
            return 0

        new_node = CLLNode(deal)

        if self.head is None:
            new_node.next = new_node
            self.head = new_node
            self.tail = new_node
            self.current = new_node
            self.size = 1
            return 4

        assert self.tail is not None
        new_node.next = self.head
        self.tail.next = new_node
        self.tail = new_node
        self.size += 1
        return 3

    def advance_ticker(self) -> tuple[Deal | None, bool]:
        """Advance the spotlight cursor to the next urgent deal in O(1) time.

        When current is at tail, current.next wraps directly back to head.

        Time Complexity: O(1)
        Space Complexity: O(1)

        Returns:
            Tuple of (newly_selected_deal_or_none, wrapped_around_to_head).
        """
        if self.current is None:
            return None, False

        wrapped_to_head = self.current is self.tail
        assert self.current.next is not None
        self.current = self.current.next
        return self.current.deal, wrapped_to_head

    def remove_by_id(self, deal_id: int) -> tuple[bool, int]:
        """Remove a deal by deal_id while preserving tail.next == head invariant.

        Handles empty list, single-node removal, head removal, tail removal,
        middle removal, and safe cursor recovery if current is deleted.

        Time Complexity: O(n) traversal, O(1) circular pointer unlink.
        Space Complexity: O(1)

        Returns:
            Tuple of (removed_bool, pointer_relinks).
        """
        if self.head is None or self.tail is None:
            return False, 0

        prev: CLLNode = self.tail
        curr: CLLNode = self.head
        steps = 0

        while steps < self.size:
            if curr.deal.deal_id == deal_id:
                if self.size == 1:
                    curr.next = None
                    self.head = None
                    self.tail = None
                    self.current = None
                    self.size = 0
                    return True, 4

                pointer_relinks = 0
                next_node = curr.next
                assert next_node is not None

                if self.current is curr:
                    self.current = next_node
                    pointer_relinks += 1

                if curr is self.head:
                    self.head = next_node
                    self.tail.next = self.head
                    pointer_relinks += 2
                elif curr is self.tail:
                    prev.next = self.head
                    self.tail = prev
                    pointer_relinks += 2
                else:
                    prev.next = next_node
                    pointer_relinks += 1

                curr.next = None
                self.size -= 1
                return True, pointer_relinks

            prev = curr
            assert curr.next is not None
            curr = curr.next
            steps += 1

        return False, 0

    def sync_with_live_deals(self, active_deals: list[Deal]) -> tuple[int, int]:
        """Synchronize the circular ticker against live active deals.

        1. Removes any node in the ring that is no longer urgent (expired or > 1h)
           or no longer present in active_deals.
        2. Inserts any deal in active_deals that newly qualifies (0 < hours <= 1.0).

        Time Complexity: O(m * n) where m is urgent ring size and n is active deals.
        Space Complexity: O(m) for collecting IDs to prune.

        Returns:
            Tuple of (added_count, removed_count).
        """
        # Collect IDs currently in the ring that should be removed
        ids_to_remove: list[int] = []
        if self.head is not None:
            curr = self.head
            steps = 0
            while curr is not None and steps < self.size:
                still_active = False
                for active in active_deals:
                    if active.deal_id == curr.deal.deal_id:
                        still_active = True
                        break
                if (not still_active) or (not curr.deal.is_urgent):
                    ids_to_remove.append(curr.deal.deal_id)
                curr = curr.next
                steps += 1

        removed_count = 0
        for deal_id in ids_to_remove:
            removed, _ = self.remove_by_id(deal_id)
            if removed:
                removed_count += 1

        added_count = 0
        for deal in active_deals:
            if deal.is_urgent and not self.contains_id(deal.deal_id):
                relinks = self.insert_urgent(deal)
                if relinks > 0:
                    added_count += 1

        return added_count, removed_count

    def to_ring_list(self) -> list[tuple[Deal, bool]]:
        """Export exactly self.size nodes starting from head, flagging current cursor.

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        items: list[tuple[Deal, bool]] = []
        if self.head is None:
            return items
        curr = self.head
        steps = 0
        while curr is not None and steps < self.size:
            items.append((curr.deal, curr is self.current))
            curr = curr.next
            steps += 1
        return items

    def verify_circular_invariant(self) -> bool:
        """Verify structural circularity (tail.next is head) and exact node count.

        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        if self.size == 0:
            return self.head is None and self.tail is None and self.current is None

        if self.head is None or self.tail is None or self.current is None:
            return False

        if self.tail.next is not self.head:
            return False

        # Walk size steps and verify we land back on head
        curr = self.head
        steps = 0
        while steps < self.size:
            if curr is None:
                return False
            curr = curr.next
            steps += 1
        return curr is self.head
