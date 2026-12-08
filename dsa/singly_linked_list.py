"""Singly Linked List implementation for volatile store clearance deals (CLO1 & CLO4).

Why Singly Linked Lists for ExpiryRadar (CLO1 Justification):
    Clearance deals expire continuously every hour. In a contiguous static array,
    deleting an expired deal at index i requires shifting all subsequent elements
    leftward (O(n) shifts per deletion, degrading a batch sweep of k expired items
    to O(k * n)). With a Singly Linked List, unlinking an expired node during a
    single linear sweep requires only O(1) pointer reassignment (prev.next = curr.next)
    with zero element shifting and zero contiguous buffer reallocation.
"""

from __future__ import annotations

from dsa.models import Deal, StorePruneStat


class SLLNode:
    """Explicit Singly Linked List node storing one Deal and a next pointer."""

    __slots__ = ("deal", "next")

    def __init__(self, deal: Deal, next_node: SLLNode | None = None) -> None:
        self.deal: Deal = deal
        self.next: SLLNode | None = next_node


class ActiveStoreDeals:
    """Singly Linked List holding a single store's live clearance deals.

    Maintains explicit head and tail pointers for O(1) insertions at either end
    and supports single-pass O(n) in-place expiry pruning with O(1) node unlinking.
    """

    def __init__(self, store_name: str) -> None:
        self.store_name: str = store_name
        self.head: SLLNode | None = None
        self.tail: SLLNode | None = None
        self.size: int = 0

    def __len__(self) -> int:
        """Return number of active deals in O(1) time."""
        return self.size

    def is_empty(self) -> bool:
        """Return True if this store currently has no active deals. O(1)."""
        return self.head is None

    def insert_head(self, deal: Deal) -> int:
        """Insert a new flash deal at the head of the list.

        Time Complexity: O(1)
        Space Complexity: O(1)

        Returns:
            Number of pointer assignments performed.
        """
        new_node = SLLNode(deal, self.head)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            pointer_relinks = 2
        else:
            self.head = new_node
            pointer_relinks = 2
        self.size += 1
        return pointer_relinks

    def insert_tail(self, deal: Deal) -> int:
        """Append a new deal at the tail of the list using the tail pointer.

        Time Complexity: O(1)
        Space Complexity: O(1)

        Returns:
            Number of pointer assignments performed.
        """
        new_node = SLLNode(deal, None)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
            pointer_relinks = 2
        else:
            assert self.tail is not None
            self.tail.next = new_node
            self.tail = new_node
            pointer_relinks = 2
        self.size += 1
        return pointer_relinks

    def delete_by_id(self, deal_id: int) -> tuple[Deal | None, int, int]:
        """Remove the first node matching deal_id by relinking pointers in-place.

        Time Complexity: O(n) traversal, O(1) pointer unlink upon match.
        Space Complexity: O(1)

        Returns:
            Tuple of (removed_deal_or_none, nodes_traversed, pointer_relinks).
        """
        prev: SLLNode | None = None
        curr: SLLNode | None = self.head
        nodes_traversed = 0

        while curr is not None:
            nodes_traversed += 1
            if curr.deal.deal_id == deal_id:
                removed = curr.deal
                pointer_relinks = 0

                if prev is None:
                    # Removing head node
                    self.head = curr.next
                    pointer_relinks += 1
                else:
                    # Removing middle or tail node
                    prev.next = curr.next
                    pointer_relinks += 1

                if curr is self.tail:
                    self.tail = prev
                    pointer_relinks += 1

                curr.next = None
                self.size -= 1
                return removed, nodes_traversed, pointer_relinks

            prev = curr
            curr = curr.next

        return None, nodes_traversed, 0

    def decrement_and_prune_expired(self, hours: float = 1.0) -> tuple[list[Deal], int, int]:
        """Decrement remaining hours on all deals and unlink expired nodes in one pass.

        Time Complexity: O(n) single pass; O(1) pointer unlink per expired node
            with ZERO array element shifting.
        Space Complexity: O(k) for the returned list of k pruned deals (O(1) auxiliary
            during pointer mutation).

        Args:
            hours: Number of simulated hours elapsed (must be >= 0.0).

        Returns:
            Tuple of (pruned_deals, nodes_traversed, pointer_relinks).
        """
        if hours < 0.0:
            raise ValueError("hours elapsed cannot be negative")

        pruned_deals: list[Deal] = []
        nodes_traversed = 0
        pointer_relinks = 0

        prev: SLLNode | None = None
        curr: SLLNode | None = self.head

        while curr is not None:
            nodes_traversed += 1
            next_node = curr.next
            curr.deal.hours_until_expiry = round(curr.deal.hours_until_expiry - hours, 2)

            if curr.deal.hours_until_expiry <= 0.0:
                # Unlink curr in O(1) without shifting subsequent elements
                pruned_deals.append(curr.deal)
                if prev is None:
                    self.head = next_node
                    pointer_relinks += 1
                else:
                    prev.next = next_node
                    pointer_relinks += 1

                if curr is self.tail:
                    self.tail = prev
                    pointer_relinks += 1

                curr.next = None
                self.size -= 1
            else:
                prev = curr

            curr = next_node

        return pruned_deals, nodes_traversed, pointer_relinks

    def prune_currently_expired(self) -> tuple[list[Deal], int, int]:
        """Unlink all nodes already at hours_until_expiry <= 0.0 without decrementing.

        Time Complexity: O(n) single pass; O(1) per unlinked node.
        Space Complexity: O(k) for the returned pruned deals list.

        Returns:
            Tuple of (pruned_deals, nodes_traversed, pointer_relinks).
        """
        return self.decrement_and_prune_expired(0.0)

    def to_list(self) -> list[Deal]:
        """Traverse the SLL and export a snapshot Python list of Deals.

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        snapshot: list[Deal] = []
        curr = self.head
        while curr is not None:
            snapshot.append(curr.deal)
            curr = curr.next
        return snapshot


class StoreBucketNode:
    """Linked-list node pairing a store name with its ActiveStoreDeals SLL."""

    __slots__ = ("store_name", "deals", "next")

    def __init__(
        self,
        store_name: str,
        deals: ActiveStoreDeals,
        next_node: StoreBucketNode | None = None,
    ) -> None:
        self.store_name: str = store_name
        self.deals: ActiveStoreDeals = deals
        self.next: StoreBucketNode | None = next_node


class StoreDirectory:
    """Linked collection of per-store ActiveStoreDeals Singly Linked Lists.

    Avoids Python dict/hash-map shortcuts inside dsa/ by maintaining a clean
    linked list of store buckets (S stores, typically 6-10 neighborhood outlets).
    """

    def __init__(self) -> None:
        self.head: StoreBucketNode | None = None
        self.tail: StoreBucketNode | None = None
        self.store_count: int = 0

    def get_store(self, store_name: str) -> ActiveStoreDeals | None:
        """Find a store's ActiveStoreDeals list by name. Time: O(S), Space: O(1)."""
        curr = self.head
        while curr is not None:
            if curr.store_name == store_name:
                return curr.deals
            curr = curr.next
        return None

    def get_or_create_store(self, store_name: str) -> ActiveStoreDeals:
        """Return existing store SLL or append a new StoreBucketNode. Time: O(S)."""
        existing = self.get_store(store_name)
        if existing is not None:
            return existing

        new_sll = ActiveStoreDeals(store_name)
        new_bucket = StoreBucketNode(store_name, new_sll, None)
        if self.head is None:
            self.head = new_bucket
            self.tail = new_bucket
        else:
            assert self.tail is not None
            self.tail.next = new_bucket
            self.tail = new_bucket
        self.store_count += 1
        return new_sll

    def insert_deal(self, deal: Deal, at_head: bool = False) -> int:
        """Insert a deal into its store's ActiveStoreDeals SLL.

        Time Complexity: O(S) store lookup + O(1) SLL insertion.
        """
        store_sll = self.get_or_create_store(deal.store_name)
        if at_head:
            return store_sll.insert_head(deal)
        return store_sll.insert_tail(deal)

    def delete_deal_by_id(self, deal_id: int) -> tuple[Deal | None, int, int]:
        """Delete a deal by ID across all store SLLs. Time: O(n), Space: O(1)."""
        total_traversed = 0
        curr = self.head
        while curr is not None:
            removed, traversed, relinks = curr.deals.delete_by_id(deal_id)
            total_traversed += traversed
            if removed is not None:
                return removed, total_traversed, relinks
            curr = curr.next
        return None, total_traversed, 0

    def iter_stores(self) -> list[ActiveStoreDeals]:
        """Return all registered ActiveStoreDeals SLLs in insertion order. O(S)."""
        stores: list[ActiveStoreDeals] = []
        curr = self.head
        while curr is not None:
            stores.append(curr.deals)
            curr = curr.next
        return stores

    def total_deal_count(self) -> int:
        """Return total active deals across all stores. Time: O(S), Space: O(1)."""
        total = 0
        curr = self.head
        while curr is not None:
            total += curr.deals.size
            curr = curr.next
        return total

    def collect_all_active_deals(self) -> list[Deal]:
        """Traverse every store SLL and return a combined snapshot list. Time: O(n)."""
        all_deals: list[Deal] = []
        curr_store = self.head
        while curr_store is not None:
            curr_node = curr_store.deals.head
            while curr_node is not None:
                all_deals.append(curr_node.deal)
                curr_node = curr_node.next
            curr_store = curr_store.next
        return all_deals

    def decrement_and_prune_all(
        self, hours: float = 1.0
    ) -> tuple[list[Deal], int, int, list[StorePruneStat]]:
        """Run single-pass expiry pruning across every store's SLL.

        Time Complexity: O(n) total across all stores.
        Space Complexity: O(k + S) for k pruned deals and S store stats.

        Returns:
            Tuple of (all_pruned_deals, total_nodes_traversed, total_pointer_relinks, store_stats).
        """
        all_pruned: list[Deal] = []
        total_traversed = 0
        total_relinks = 0
        store_stats: list[StorePruneStat] = []

        curr_store = self.head
        while curr_store is not None:
            pruned, traversed, relinks = curr_store.deals.decrement_and_prune_expired(hours)
            for deal in pruned:
                all_pruned.append(deal)
            total_traversed += traversed
            total_relinks += relinks
            store_stats.append(
                StorePruneStat(
                    store_name=curr_store.store_name,
                    pruned_count=len(pruned),
                    remaining_count=curr_store.deals.size,
                    nodes_traversed=traversed,
                    pointer_relinks=relinks,
                )
            )
            curr_store = curr_store.next

        return all_pruned, total_traversed, total_relinks, store_stats
