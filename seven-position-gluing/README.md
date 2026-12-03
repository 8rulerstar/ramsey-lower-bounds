# A seven-position layer in a twelve-position Ramsey construction

The graphs in this directory give **R(8,18) ≥ 1134** and **R(8,24) ≥ 1950**. Both use the same 102-vertex common induced subgraph. The first uses the four-position layer from [general gluing](../general-gluing/README.md), which previously gave 1133. The second uses the seven-position layer proved below.

| Ramsey number | Witness order | Edges | Construction |
|---|---:|---:|---|
| R(8,18) | 1133 | 228876 | Four positions for the private vertices of H, one for those of G, seven for the common part |
| R(8,24) | 1949 | 562798 | Seven positions for the private vertices of H, one for those of G, twelve for the common part |

## The seven-position layer

A (k,p)-graph contains neither a k-clique nor an independent set of size p. Suppose a (k,p)-graph H and a (k,q)-graph G share an induced graph M of order m. For k ≥ 4 and p,q ≥ 2,

$$
R(k+1,3p+q-3) \ge 7|V(H)| + |V(G)| + 4m + 1.
$$

Identify the two copies of M to obtain Γ, and leave the private vertices of H and G nonadjacent across the two parts. Give each vertex in M all twelve positions in the cyclic group of order 12. Give each private vertex of H positions 0 through 6, and each private vertex of G position 7. For distinct positions use relation P at circular distance 3 or 4, Q at distance 1, 2 or 5, and neither at distance 6. Copies (j,a) and (l,b) are adjacent precisely when one of two conditions holds.

- j=l and a,b are in relation P.
- j,l are adjacent in Γ and either a=b or a,b are in relation Q.

The order is 12m + 7(|V(H)|−m) + (|V(G)|−m).

**Independent sets.** A nonempty set of positions with no P-pair is a label. Two labels are separated if they are disjoint and contain no Q-pair between them. The finite colour table in [colouring12.json](colouring12.json) assigns each label at least as many distinct colours as its size. Separated labels have disjoint colour sets. Labels inside positions 0 through 6 use only colours 0,1,2, and the singleton at position 7 uses colour 3. The verifier enumerates all 120 labels and checks all 159 separated pairs.

Let I be an independent set of the constructed graph. Its nonempty intersection with the copies of each original vertex j gives a label. Fix a colour and collect the original vertices whose labels have that colour. If two of them were adjacent in Γ, independence of I would force their labels to be separated, contradicting the common colour. Each colour thus accounts for an independent set, contained in H for colours 0,1,2 and in G for colour 3. Summing the four sizes counts each label at least as many times as the number of positions it occupies. Hence |I| ≤ 3(p−1)+(q−1).

**Cliques.** A fibre consists of the copies of one original vertex. For this pattern the full product of a triangle and the position set has no 5-clique. The verifier checks this finite fact on all 36 vertices. Every clique meeting at most three fibres embeds into that product. If a clique meets r ≥ 4 fibres and has at least r+2 vertices, either one fibre contains three vertices or two contain two each. In the first case take three vertices there and one from each of two other fibres. In the second case take the two pairs and one vertex from a third fibre. Both yield a 5-clique in three fibres. Consequently every clique has size at most max(4,ω(Γ)+1). A clique of Γ lies entirely in H or G, giving ω(Γ) ≤ k−1. This proves the inequality.

The same argument verifies the earlier seven-position cyclic pattern, with P at distance 1 and Q at all other positive distances. Its private layer {0,1,3,4} uses two colours and the singleton at 2 uses a third colour. Its 28 labels, 14 separated pairs and three-fibre clique check give the bound R(k+1,2p+q−2) ≥ 4|V(H)| + |V(G)| + 2m + 1. The colour table and the input graphs are in [general gluing](../general-gluing/README.md).

## Three grid patterns

Arrange the twelve positions in three columns and four rows. Within each row, assign P to every pair. Within each column, remove one perfect matching from its complete graph on four points and assign P to the four remaining edges. Assign Q exactly to pairs in different rows and different columns. The removed pairs have neither relation. The cyclic example uses the column and row coordinates of each position modulo 3 and modulo 4. It corresponds to choosing the same matching in every column.

On four rows there are three perfect matchings. Row permutations induce all six permutations of these matchings, and the three columns may be permuted arbitrarily. The resulting three choices up to isomorphism are shown below. The complement of Q has columns as its maximal cliques of size four and rows as its maximal cliques of size three. Thus every pattern isomorphism preserves the grid and the three matching multiplicity types are distinct. Each representative satisfies the seven-position theorem above.

| Removed matchings | Seven-position layers | Ordered choices of layer and side | Labels |
|---|---:|---:|---:|
| All equal | 24 | 120 | 120 |
| Exactly two equal | 8 | 40 | 116 |
| All distinct | 12 | 60 | 114 |

The counts are for fixed position numbers. Every listed layer allows any of its five outside positions as the side. To see why the enumeration is exhaustive, take any four positions in the proposed layer and form their Q-connected components. If every component contains no P-pair, the components are pairwise separated labels requiring at least four distinct colours in total. Such a layer is impossible. The verifier applies this obstruction to all 792 seven-position subsets. Among the survivors, every layer/side pair is a row-and-column permutation of a stored, verified colouring. The three-fibre test also passes for each grid pattern.

Run `python3 check_grid.py` to reproduce this classification from [the grid colourings](grid-colourings.json). Positions are numbered 4 × column + row. Label keys and colour values are bitmasks with bit i representing position or colour i.

## Building the 102-vertex common part

Use the zero-based numbering of H204, G114 and P101. The first 101 vertices of H204 and G114 induce P101. Vertex 202 of H204 is adjacent to every vertex of P101. In G114 delete vertices 107 and 108 and add a new vertex adjacent precisely to P101. The resulting graph G113cone shares P101 together with the added vertex with H204, so m=102.

G113cone is a (7,6)-graph. A 7-clique through the new vertex would require a 6-clique in P101. An independent set of size 6 through it would require five independent private vertices. G114 had 44 independent 5-sets among its 13 private vertices, and each contains 107 or 108. The verifier also checks the (7,6) and (7,7) conditions directly on G113cone and H204. The two orders in the table are 4·204+113+2·102 and 7·204+113+4·102. Their independence bounds are 2·6+5=17 and 3·6+5=23, respectively.

**A further consequence.** An extremal (k,p)-graph H contains a (k−1)-clique. Otherwise adding a universal vertex would give a larger (k,p)-graph. Use that clique for both G and M, with q=2. The twelve-position construction then gives

$$
R(k+1,3p-1) \ge 7R(k,p)+5k-11.
$$

In H204, vertices 0,1,5,6,22,141 form a 6-clique. The same substitution gives **R(8,20) ≥ 7·204+5·6+1 = 1459**.

## Reproduce

Run `python3 check.py` here with Python 3.10 or later. The checker uses the standard library. It reconstructs G113cone from G114, checks both common embeddings and both base graphs, verifies the colours and clique conditions, and compares every entry of both compressed adjacency matrices with the proved construction. The compressed files expand to an order followed by one binary adjacency row per vertex.

| Uncompressed matrix | SHA-256 |
|---|---|
| R8_18_1133.txt | `9bc43f7419f62581e5d97f713ef657f2921635b688efd450f4183c163621837a` |
| R8_24_1949.txt | `da5167436cd512e0f042448ccdc2801002937c2a53baa6301d882c60f7def0f3` |
