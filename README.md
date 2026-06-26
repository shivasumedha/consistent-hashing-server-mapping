# Consistent Hashing for Server Mapping

**Task 8 — Load Balancing & Scheduling Algorithms**
Assigned to: Chigili Shiva Sumedha

## Objective

Understand and implement consistent hashing: a technique used to map users
(or any keys) to servers in a way that stays *stable* even as servers are
added or removed — used in real systems like Redis Cluster and CDNs.

## The Problem It Solves

A naive approach maps users to servers using `hash(user_id) % number_of_servers`.
This works, but the moment you add or remove a server, `number_of_servers`
changes — which reshuffles almost **every** user to a different server.
In a cache or database, that means a flood of cache misses / data movement.

**Consistent hashing fixes this** by hashing both servers and users onto a
shared circular space (a "hash ring"). A user is owned by the next server
found walking clockwise from the user's position. Adding a server only
affects the small slice of the ring near it — everyone else is untouched.

## How It Works

1. Hash each server (node) onto points on a ring (0 to a very large max value).
2. To improve load balance, each server is actually placed at **multiple**
   points on the ring ("virtual nodes" / replicas) instead of just one.
3. Hash the incoming `user_id` onto the same ring.
4. Walk clockwise from the user's point. The first server you reach owns
   that user.
5. Adding/removing a server only changes ownership for the arc of the ring
   immediately surrounding it.

See `hash_ring_diagram.png` for a visual of this.

## Files

| File | Purpose |
|---|---|
| `consistent_hash.py` | Core `ConsistentHashRing` class + `assign_user()` function |
| `demo_remapping.py` | Proves minimal remapping vs. naive `% N` hashing |
| `draw_ring.py` | Generates `hash_ring_diagram.png` |
| `hash_ring_diagram.png` | Visual diagram deliverable |
| `README.md` | This file |

## Usage

```python
from consistent_hash import ConsistentHashRing, assign_user
import json

ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)

input_json = json.dumps({"user_id": 5001})
print(assign_user(ring, input_json))
# {"assigned_node": "Node_2"}
```

### Adding a node (only minimal remapping happens)

```python
ring.add_node("Node_3")
```

## Results / Acceptance Criteria Verification

Run `python demo_remapping.py` to reproduce these results:

- **Consistency**: the same `user_id` always maps to the same node
  (confirmed — 5 repeated lookups for `user_id=5001` all returned `Node_2`).
- **Load distribution**: with 100 virtual nodes per server, ~10,000 sample
  users were spread roughly evenly across 3 nodes (~31-37% each).
- **Minimal remapping when adding a node**:
  - Naive `hash % N`: **~75%** of users got remapped.
  - Consistent hashing: only **~23%** of users got remapped
    (close to the theoretical ideal of `1/4 = 25%` when going from 3 to 4 nodes).

This confirms consistent hashing remaps roughly **3x fewer users** than the
naive approach when scaling the cluster, satisfying the acceptance criteria.

## Why It Matters

This exact mechanism is used by:
- **Redis Cluster** — to shard keys across nodes
- **CDNs** — to route requests to the nearest/least-loaded cache server
  without massive cache invalidation when servers scale up/down
- **DynamoDB, Cassandra** — for partitioning data across nodes

## Key Concepts Learned

- Hashing (SHA-256 used here to map keys to large integers)
- Consistent hashing & hash rings
- Virtual nodes / replicas for load balancing
- Why minimal remapping matters in distributed systems