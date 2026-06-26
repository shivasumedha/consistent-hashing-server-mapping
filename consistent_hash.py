import hashlib
import bisect
import json


class ConsistentHashRing:
    def __init__(self, nodes=None, virtual_nodes=100):
        """
        nodes: list of node names, e.g. ["Node_0", "Node_1", "Node_2"]
        virtual_nodes: how many positions to place per physical node on
                       the ring. More replicas = more even distribution.
        """
        self.virtual_nodes = virtual_nodes
        self.ring = {}          # hash_value -> node_name
        self.sorted_hashes = [] # sorted list of hash_values (for binary search)
        self.nodes = set()

        if nodes:
            for node in nodes:
                self.add_node(node)

    @staticmethod
    def _hash(key: str) -> int:
        """Hash a string key into an integer using SHA-256."""
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return int(digest, 16)

    def add_node(self, node_name: str):
        """Add a physical node by placing its virtual replicas on the ring."""
        if node_name in self.nodes:
            return  # already present
        self.nodes.add(node_name)

        for i in range(self.virtual_nodes):
            virtual_key = f"{node_name}#{i}"
            h = self._hash(virtual_key)
            self.ring[h] = node_name
            bisect.insort(self.sorted_hashes, h)

    def remove_node(self, node_name: str):
        """Remove a physical node and all its virtual replicas from the ring."""
        if node_name not in self.nodes:
            return
        self.nodes.discard(node_name)

        for i in range(self.virtual_nodes):
            virtual_key = f"{node_name}#{i}"
            h = self._hash(virtual_key)
            if h in self.ring:
                del self.ring[h]
                idx = bisect.bisect_left(self.sorted_hashes, h)
                if idx < len(self.sorted_hashes) and self.sorted_hashes[idx] == h:
                    self.sorted_hashes.pop(idx)

    def get_node(self, key) -> str:
        """
        Given a key (e.g. a user_id), find which node owns it:
        hash the key, then walk clockwise on the ring to the
        nearest node hash >= key hash (wrap around if needed).
        """
        if not self.ring:
            raise ValueError("No nodes available in the ring")

        h = self._hash(str(key))
        idx = bisect.bisect(self.sorted_hashes, h)

        # Wrap around the ring if we've gone past the last node
        if idx == len(self.sorted_hashes):
            idx = 0

        node_hash = self.sorted_hashes[idx]
        return self.ring[node_hash]


def assign_user(ring: ConsistentHashRing, input_json: str) -> str:
    """
    Takes a JSON string like {"user_id": 5001}
    Returns a JSON string like {"assigned_node": "Node_2"}
    """
    data = json.loads(input_json)
    user_id = data["user_id"]
    node = ring.get_node(user_id)
    return json.dumps({"assigned_node": node})


if __name__ == "__main__":
    # Quick manual test
    ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)

    sample_input = json.dumps({"user_id": 5001})
    print("Input: ", sample_input)
    print("Output:", assign_user(ring, sample_input))