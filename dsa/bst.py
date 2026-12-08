"""Binary Search Tree (DealBST) keyed by unique integer deal_id (CLO5).

Provides O(log n) average-case dynamic search, insertion, and deletion on live
clearance deals without re-sorting a contiguous array on every mutation, plus
O(n) in-order traversal producing deals naturally sorted by deal_id ascending.
"""

from __future__ import annotations

import time

from dsa.models import Deal, SearchResult


class BSTNode:
    """Explicit Binary Search Tree node with left and right child pointers."""

    __slots__ = ("deal", "left", "right")

    def __init__(
        self,
        deal: Deal,
        left: BSTNode | None = None,
        right: BSTNode | None = None,
    ) -> None:
        self.deal: Deal = deal
        self.left: BSTNode | None = left
        self.right: BSTNode | None = right


class DealBST:
    """Binary Search Tree indexing live Deal objects by deal_id.

    Ordering Invariant:
        For every node N:
        - All deal_ids in N.left are strictly < N.deal.deal_id.
        - All deal_ids in N.right are strictly > N.deal.deal_id.
    """

    def __init__(self) -> None:
        self.root: BSTNode | None = None
        self.size: int = 0

    def __len__(self) -> int:
        """Return total nodes stored in the BST. Time: O(1)."""
        return self.size

    def is_empty(self) -> bool:
        """Return True if the BST has no nodes. Time: O(1)."""
        return self.root is None

    def insert(self, deal: Deal) -> int:
        """Insert a Deal into the BST keyed by deal.deal_id.

        If a node with the same deal_id already exists, updates its payload
        in-place without changing tree size.

        Time Complexity: O(h) -> O(log n) average, O(n) worst case.
        Space Complexity: O(1) iterative traversal.

        Returns:
            Number of key comparisons performed during insertion.
        """
        if self.root is None:
            self.root = BSTNode(deal)
            self.size = 1
            return 0

        comparisons = 0
        curr: BSTNode | None = self.root
        while curr is not None:
            comparisons += 1
            if deal.deal_id == curr.deal.deal_id:
                curr.deal = deal
                return comparisons

            if deal.deal_id < curr.deal.deal_id:
                if curr.left is None:
                    curr.left = BSTNode(deal)
                    self.size += 1
                    return comparisons
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = BSTNode(deal)
                    self.size += 1
                    return comparisons
                curr = curr.right

        return comparisons

    def search(self, deal_id: int) -> SearchResult:
        """Locate a Deal by deal_id using BST binary branching.

        Time Complexity: O(h) -> O(log n) average, O(n) worst case.
        Space Complexity: O(1) search space (O(h) for visited_ids trace).

        Returns:
            SearchResult containing found_deal (or None), comparisons,
            visited_ids path from root, and nanosecond latency.
        """
        start_ns = time.perf_counter_ns()
        comparisons = 0
        visited_ids: list[int] = []
        curr = self.root

        while curr is not None:
            comparisons += 1
            visited_ids.append(curr.deal.deal_id)
            if deal_id == curr.deal.deal_id:
                elapsed_ns = time.perf_counter_ns() - start_ns
                return SearchResult(
                    found_deal=curr.deal,
                    algorithm="DealBST Search",
                    comparisons=comparisons,
                    prep_comparisons=0,
                    elapsed_ns=elapsed_ns,
                    visited_ids=visited_ids,
                    index=-1,
                )

            if deal_id < curr.deal.deal_id:
                curr = curr.left
            else:
                curr = curr.right

        elapsed_ns = time.perf_counter_ns() - start_ns
        return SearchResult(
            found_deal=None,
            algorithm="DealBST Search",
            comparisons=comparisons,
            prep_comparisons=0,
            elapsed_ns=elapsed_ns,
            visited_ids=visited_ids,
            index=-1,
        )

    def delete(self, deal_id: int) -> tuple[bool, int]:
        """Delete a node by deal_id handling all 3 textbook BST deletion cases.

        Cases handled:
            1. Leaf node (no children): unlink directly.
            2. Single child: promote the non-null child.
            3. Two children: replace node's deal with its in-order successor
               (minimum key in right subtree) and delete that successor.

        Time Complexity: O(h) -> O(log n) average, O(n) worst case.
        Space Complexity: O(h) recursion stack.

        Returns:
            Tuple of (deleted_flag, comparisons).
        """
        comparisons = 0
        deleted = False

        def _find_min_node(node: BSTNode) -> BSTNode:
            curr = node
            while curr.left is not None:
                curr = curr.left
            return curr

        def _delete_recursive(node: BSTNode | None, key: int) -> BSTNode | None:
            nonlocal comparisons, deleted
            if node is None:
                return None

            comparisons += 1
            if key < node.deal.deal_id:
                node.left = _delete_recursive(node.left, key)
                return node

            if key > node.deal.deal_id:
                node.right = _delete_recursive(node.right, key)
                return node

            # Match found: node.deal.deal_id == key
            deleted = True

            # Case 1: Leaf node
            if node.left is None and node.right is None:
                return None

            # Case 2: Single child
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # Case 3: Two children — swap with in-order successor
            successor = _find_min_node(node.right)
            node.deal = successor.deal
            node.right = _delete_recursive(node.right, successor.deal.deal_id)
            return node

        self.root = _delete_recursive(self.root, deal_id)
        if deleted:
            self.size -= 1
        return deleted, comparisons

    def inorder_traversal(self) -> list[Deal]:
        """Perform Left-Root-Right traversal returning deals sorted by deal_id.

        Time Complexity: O(n)
        Space Complexity: O(n) output list + O(h) recursion stack.
        """
        ordered: list[Deal] = []

        def _traverse(node: BSTNode | None) -> None:
            if node is None:
                return
            _traverse(node.left)
            ordered.append(node.deal)
            _traverse(node.right)

        _traverse(self.root)
        return ordered

    def height(self) -> int:
        """Compute the height (number of levels) of the BST.

        Returns 0 for an empty tree, 1 for a single-node tree.
        Time Complexity: O(n)
        Space Complexity: O(h)
        """
        def _height(node: BSTNode | None) -> int:
            if node is None:
                return 0
            left_h = _height(node.left)
            right_h = _height(node.right)
            return 1 + (left_h if left_h >= right_h else right_h)

        return _height(self.root)

    def iter_nodes_preorder(self) -> list[Deal]:
        """Return deals in Root-Left-Right pre-order for tree visualization. O(n)."""
        nodes: list[Deal] = []

        def _preorder(node: BSTNode | None) -> None:
            if node is None:
                return
            nodes.append(node.deal)
            _preorder(node.left)
            _preorder(node.right)

        _preorder(self.root)
        return nodes

    def iter_edges(self) -> list[tuple[int, int, str]]:
        """Export directed parent-to-child edges as (parent_id, child_id, 'L'|'R').

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        edges: list[tuple[int, int, str]] = []

        def _collect(node: BSTNode | None) -> None:
            if node is None:
                return
            if node.left is not None:
                edges.append((node.deal.deal_id, node.left.deal.deal_id, "L"))
                _collect(node.left)
            if node.right is not None:
                edges.append((node.deal.deal_id, node.right.deal.deal_id, "R"))
                _collect(node.right)

        _collect(self.root)
        return edges
