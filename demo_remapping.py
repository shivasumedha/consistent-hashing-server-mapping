from consistent_hash import ConsistentHashRing

NUM_USERS = 10000


def naive_mapping(user_id, num_nodes):
    return f"Node_{user_id % num_nodes}"


def test_consistency():
    print("=== Consistency check: same user always maps to same node ===")
    ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)
    results = [ring.get_node(5001) for _ in range(5)]
    print(f"5 repeated lookups for user_id=5001: {results}")
    assert len(set(results)) == 1, "Inconsistent mapping detected!"
    print("PASS: consistent mapping confirmed")
    print()


def test_distribution():
    print("=== Load distribution check across nodes ===")
    ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)
    counts = {}
    for uid in range(NUM_USERS):
        node = ring.get_node(uid)
        counts[node] = counts.get(node, 0) + 1
    for node, count in sorted(counts.items()):
        print(f"{node}: {count} users ({count/NUM_USERS*100:.1f}%)")
    print()


def test_consistent_hashing_remapping():
    print("=== Consistent Hashing: Adding a node ===")
    ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)

    before = {uid: ring.get_node(uid) for uid in range(NUM_USERS)}
    ring.add_node("Node_3")
    after = {uid: ring.get_node(uid) for uid in range(NUM_USERS)}

    changed = sum(1 for uid in range(NUM_USERS) if before[uid] != after[uid])
    pct = (changed / NUM_USERS) * 100
    print(f"Users remapped after adding Node_3: {changed}/{NUM_USERS} ({pct:.2f}%)")
    print(f"(Theoretical ideal ~= 1/new_node_count = {100/4:.2f}%)")
    print()


def test_naive_mod_remapping():
    print("=== Naive hash % N: Adding a node ===")
    before = {uid: naive_mapping(uid, 3) for uid in range(NUM_USERS)}
    after = {uid: naive_mapping(uid, 4) for uid in range(NUM_USERS)}

    changed = sum(1 for uid in range(NUM_USERS) if before[uid] != after[uid])
    pct = (changed / NUM_USERS) * 100
    print(f"Users remapped after adding a 4th node: {changed}/{NUM_USERS} ({pct:.2f}%)")
    print()


if __name__ == "__main__":
    test_consistency()
    test_distribution()
    test_consistent_hashing_remapping()
    test_naive_mod_remapping()