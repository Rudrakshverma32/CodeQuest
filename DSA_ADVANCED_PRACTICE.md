# DSA independent practice and language transfer

Complete the paired theory/coding tasks and six mastery checkpoints first. These exercises extend the tested core curriculum; their implementations are for the learner and are not automatically graded here.

## 1. C-based university DSA practice
Practice each with both an empty and full data structure. Compare time and auxiliary space.
- Fixed-array stack: store top=-1; push only if top+1<capacity; pop only if top>=0. Show an overflow and underflow trace.
- Circular queue: maintain head and size; tail insertion index=(head+size) mod capacity. Record the array AND logical queue after every command.
- Singly linked list: in C, store struct Node { int data; struct Node *next; }; use NULL for no successor. For traversal, initialize PTR=START; while PTR is not NULL, visit PTR->data then PTR=PTR->next. For insertion at beginning, assign new->next=START, then START=new. For deletion, repair the predecessor link before freeing the removed node. If using an index-based textbook list, -1 is a null link, so follow LINK[PTR] rather than PTR+1. 
- Example trace: index 3 has DATA=10, LINK=5; index 5 has DATA=20, LINK=2; index 2 has DATA=30, LINK=-1. Starting PTR=3 yields order 10,20,30. Never confuse link index with the stored data.
- For dynamic allocation, check malloc returned non-NULL and release every allocated node exactly once. Use the C course's memory and lifetime lessons. The new DSA linked-list lab deliberately uses fixed node storage so there is no dynamic ownership to obscure the pointer algorithm.
- Build a binary tree and write preorder/inorder/postorder; ensure the recursive call checks NULL before dereferencing. Add linked insertion/deletion at first, last and interior positions; verify all links after each change.

## 2. Verification drills
Use a trusted standalone test project. Test sorting against the language's built-in sort on exhaustive small lists of {-1,0,1}; verify element multiplicities and stability using original indices. For a search routine, compare to a naive scan including absent keys and duplicate endpoints. For each range-query structure, apply one update then compare every interval to a direct scan. For a shortest-path solver, compare to Bellman–Ford on small nonnegative graphs, then check that every reconstructed edge exists and the weight sums to the distance. For max flow, verify capacity, flow conservation and that no residual source-to-sink path remains. Output comparison alone cannot prove asymptotic complexity or technique.

## 3. Complexity and proof practice
For each algorithm, identify the input parameters (n, V, E, alphabet, range, or capacity), worst-case vs expected vs amortized time, auxiliary memory and output cost. Trace the invariant at initialization, maintenance and termination. For greedy algorithms, supply an exchange/cut argument or a counterexample; for DP, prove recurrence and base cases by induction. Analyze why binary search halves the interval and why monotonic-stack pushes/pops total O(n). Derive the merge recurrence T(n)=2T(n/2)+O(n) by summing each recursion level. Explain when pseudo-polynomial knapsack time is not polynomial in the number of bits of the capacity.

## 4. Beyond the verified scope
- Balanced search trees: implement red-black insert/delete and prove black-height and red-child invariants. Expand B-tree search to split full nodes on descent, then borrow or merge after deletion. Test equal leaf depth and key-range ordering.
- Advanced number theory: sieve, modular exponentiation, modular inverse only for coprime cases, Chinese remainder theorem with compatibility checks. Compare tiny inputs to brute force.
- Computational geometry: exact integer orientation, segment intersection with collinear/boundary cases, convex hull, and sweep-line intersection. Avoid floating-point equality errors.
- String indexing: rank-doubling suffix arrays, LCP arrays, Aho–Corasick and suffix automata. Compare against naive string matching on small alphabets.
- Advanced range and graph work: binary lifting, lazy propagation, persistent segment trees, heavy-light decomposition, articulation points and minimum-cost flow. Establish invariants before implementing.
- Additional algorithm families: FFT/convolution, randomized quickselect and hashing, approximation algorithms with explicit guarantees, reductions and formal complexity proofs.
- External benchmark: measure several sizes and adversarial input families, record actual runtime and memory and compare with predicted growth. Do not treat a single timing or tiny sample as a proof.

These are future specialist topics, not claims of fully verified implementations or professional mastery. Do not run unreviewed source outside the existing sandbox.
