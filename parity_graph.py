"""Incremental binary parity constraints, with an explicit contradiction."""
from collections import deque
from collections.abc import Hashable

Edge = tuple[Hashable, Hashable, int]


class ParityGraph:
    """Track constraints color(u) XOR color(v) == bit over hashable labels."""

    def __init__(self):
        self._parent: dict[Hashable, Hashable] = {}
        self._offset: dict[Hashable, int] = {}
        self._size: dict[Hashable, int] = {}
        self._forest: dict[Hashable, list[tuple[Hashable, int]]] = {}
        self._contradiction: tuple[Edge, ...] | None = None

    @property
    def contradiction(self) -> tuple[Edge, ...] | None:
        """First conflicting cycle, in traversal order and with odd XOR."""
        return self._contradiction

    def _find(self, u):
        frontier, offset = u, 0
        while self._parent[frontier] != frontier:
            offset ^= self._offset[frontier]
            frontier = self._parent[frontier]
        root, original = frontier, offset
        while u != root:
            step, old = self._parent[u], self._offset[u]
            self._parent[u], self._offset[u] = root, offset
            u, offset = step, offset ^ old
        return root, original

    def _path(self, start, end):
        previous = {start: (start, 0)}
        todo = deque([start])
        while end not in previous:
            u = todo.popleft()
            for v, bit in self._forest[u]:
                if v not in previous:
                    previous[v] = (u, bit)
                    todo.append(v)
        path = []
        while end != start:
            base, bit = previous[end]
            path.append((base, end, bit))
            end = base
        return tuple(reversed(path))

    def add(self, u: Hashable, v: Hashable, bit: int = 1) -> bool:
        """Insert a constraint and return whether all inserts are consistent.

        Labels must use ordinary, stable hash and equality semantics.
        The first contradiction remains available even after more inserts.
        """
        if type(bit) is not int or bit not in (0, 1):
            raise ValueError("bit must be integer 0 or 1")
        for x in (u,v):
            if x not in self._parent:
                self._parent[x], self._offset[x], self._size[x] = x, 0, 1
                self._forest[x] = []
        a, au = self._find(u)
        b, bv = self._find(v)
        between = au ^ bv ^ bit
        if a == b:
            if between and self._contradiction is None:
                self._contradiction = self._path(u, v) + ((v, u, bit),)
        else:
            if self._size[a] < self._size[b]:
                a, b = b, a
            self._parent[b], self._offset[b] = a, between
            self._size[a] += self._size.pop(b)
            self._forest[u].append((v, bit))
            self._forest[v].append((u, bit))
        return self._contradiction is None
