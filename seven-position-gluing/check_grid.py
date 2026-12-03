"""Verify the three grid types and classify all labelled layer/side pairs."""

import json
from itertools import combinations, permutations, product
from pathlib import Path

POSITIONS = range(12)
MATCHINGS = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))


def verify(ok, message):
    if not ok:
        raise ValueError(message)


def relations(pattern):
    def kind(i, j):
        if i == j:
            return "same"
        column, row = divmod(i, 4)
        other_column, other_row = divmod(j, 4)
        if column == other_column:
            pair = tuple(sorted((row, other_row)))
            return "empty" if pair in MATCHINGS[pattern[column]] else "P"
        return "P" if row == other_row else "Q"

    return [[kind(i, j) for j in POSITIONS] for i in POSITIONS]


def forced_fourth_colour(four, relation):
    # Q-connected positions belong to the same component. If all components
    # are labels, they are pairwise separated and require at least four colours.
    components = [{i} for i in four]
    for i, j in combinations(four, 2):
        if relation[i][j] == "Q":
            a = next(c for c in components if i in c)
            b = next(c for c in components if j in c)
            if a != b:
                a.update(b)
                components.remove(b)
    return all(relation[i][j] != "P" for c in components for i, j in combinations(c, 2))


def symmetries(relation):
    for column in permutations(range(3)):
        for row in permutations(range(4)):
            perm = [4 * column[i // 4] + row[i % 4] for i in POSITIONS]
            if all(
                relation[perm[i]][perm[j]] == relation[i][j]
                for i, j in combinations(POSITIONS, 2)
            ):
                yield perm


def check_three_fibres(relation):
    vertices = list(product(range(3), POSITIONS))

    def adjacent(x, y):
        i, a = x
        j, b = y
        return relation[a][b] == "P" if i == j else relation[a][b] in {"same", "Q"}

    edges = {v: {w for w in vertices if adjacent(v, w)} for v in vertices}

    def count(candidates, size):
        if size == 1:
            return len(candidates)
        total = 0
        for index, v in enumerate(candidates):
            if len(candidates) - index < size:
                break
            total += count(
                [w for w in candidates[index + 1 :] if w in edges[v]], size - 1
            )
        return total

    verify(count(vertices, 5) == 0, "three-fibre five-clique")
    return count(vertices, 4)


def bitmask(vertices):
    return sum(1 << i for i in vertices)


def check_type(entry):
    pattern = entry["removed_matchings"]
    relation = relations(pattern)
    labels = {
        A
        for size in range(1, 13)
        for A in combinations(POSITIONS, size)
        if all(relation[i][j] != "P" for i, j in combinations(A, 2))
    }
    masks = {bitmask(A): A for A in labels}
    separated = [
        (bitmask(A), bitmask(B))
        for A, B in combinations(labels, 2)
        if all(relation[i][j] in {"P", "empty"} for i, j in product(A, B))
    ]
    forbidden = [
        set(s) for s in combinations(POSITIONS, 4) if forced_fourth_colour(s, relation)
    ]
    possible_layers = [
        s for s in combinations(POSITIONS, 7) if not any(f <= set(s) for f in forbidden)
    ]
    upper = {(s, x) for s in possible_layers for x in POSITIONS if x not in s}
    group = list(symmetries(relation))
    lower = set()
    for cert in entry["representatives"]:
        layer = set(cert["layer"])
        side = cert["side"]
        verify(
            layer <= set(POSITIONS)
            and len(layer) == 7
            and side in set(POSITIONS) - layer,
            "layer and side",
        )
        colours = {int(key): val for key, val in cert["colour_masks"].items()}
        verify(colours.keys() == masks.keys(), "label table")
        verify(colours[1 << side] == 8, "side colour")
        for mask, label in masks.items():
            colour = colours[mask]
            verify(
                0 < colour < 16 and colour.bit_count() >= len(label), "colour coverage"
            )
            verify(not set(label) <= layer or not colour & 8, "layer colours")
        verify(
            all(not (colours[a] & colours[b]) for a, b in separated),
            "separated colours",
        )
        lower.update((tuple(sorted(p[i] for i in layer)), p[side]) for p in group)
    verify(lower == upper, "upper and lower classifications differ")
    fours = check_three_fibres(relation)
    print(
        f"{pattern}: {len(possible_layers)} layers, {len(lower)} layer/side pairs, "
        f"{len(labels)} labels, {len(separated)} separated pairs, {fours} four-cliques in three fibres"
    )


if __name__ == "__main__":
    cases = json.loads(Path(__file__).with_name("grid-colourings.json").read_text())
    verify(
        [c["removed_matchings"] for c in cases] == [[0, 0, 0], [0, 0, 1], [0, 1, 2]],
        "grid types",
    )
    for case in cases:
        check_type(case)
