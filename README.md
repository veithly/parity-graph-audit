# Parity graph audit

Check a stream of binary constraints of the form “these labels have equal
colors” (0) or “these labels have different colors” (1). The checker
returns whether the constraints still admit an assignment and gives you a
closed walk of supplied constraints whose parity XOR is 1 if they do not.

    >>> from parity_graph import ParityGraph
    >>> g = ParityGraph()
    >>> g.add("red", "green")
    True
    >>> g.add("green", "blue")
    True
    >>> g.add("blue", "red")
    False
    >>> sorted(edge[2] for edge in g.contradiction)
    [1, 1, 1]

Labels need stable equality and hashing. This class is insertion-only.
It uses weighted union-find with path compression; each successful merge
is saved in a spanning forest. At the first conflict the forest yields
a witness path plus the conflicting edge. Later additions cannot erase
that witness. If no conflicts occur, the checked graph is bipartite when
all supplied edges have bit 1.

Python 3.10+; run python -m unittest -v and python -m doctest README.md.
The tests verify the first conflict against exhaustive assignments on
1,600 seeded constraint streams. MIT license.
