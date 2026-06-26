import math
import matplotlib.pyplot as plt
from consistent_hash import ConsistentHashRing

MAX_HASH = 2 ** 256  # SHA-256 produces values in this range


def angle_for_hash(h):
    """Convert a hash value into an angle (radians) around the circle."""
    return 2 * math.pi * (h / MAX_HASH)


def draw_ring(ring: ConsistentHashRing, sample_user_id, filename):
    fig, ax = plt.subplots(figsize=(7, 7))
    radius = 1.0

    circle = plt.Circle((0, 0), radius, fill=False, color="gray", linewidth=1.5)
    ax.add_artist(circle)

    colors = {"Node_0": "#1D9E75", "Node_1": "#378ADD", "Node_2": "#D85A30", "Node_3": "#854F0B"}

    # Show only ONE representative point per physical node (its first virtual replica)
    plotted_nodes = {}
    for h, node in ring.ring.items():
        if node not in plotted_nodes:
            plotted_nodes[node] = h

    # Figure out label angles, then nudge apart any that are too close together
    label_points = []
    for node, h in plotted_nodes.items():
        label_points.append([angle_for_hash(h), node])

    user_hash = ring._hash(str(sample_user_id))
    user_angle = angle_for_hash(user_hash)
    label_points.append([user_angle, f"user_id={sample_user_id}"])

    label_points.sort(key=lambda p: p[0])
    min_gap = math.radians(18)
    for i in range(1, len(label_points)):
        if label_points[i][0] - label_points[i - 1][0] < min_gap:
            label_points[i][0] = label_points[i - 1][0] + min_gap

    label_lookup = {text: ang for ang, text in label_points}

    for node, h in plotted_nodes.items():
        true_angle = angle_for_hash(h)
        x, y = radius * math.cos(true_angle), radius * math.sin(true_angle)
        ax.plot(x, y, "o", markersize=14, color=colors.get(node, "black"))

        label_angle = label_lookup[node]
        lx, ly = radius * 1.35 * math.cos(label_angle), radius * 1.35 * math.sin(label_angle)
        ax.plot([x * 1.05, lx * 0.92], [y * 1.05, ly * 0.92], color="gray", linewidth=0.7, linestyle="--")
        ax.text(lx, ly, node, ha="center", va="center", fontsize=11, fontweight="bold")

    ux, uy = radius * math.cos(user_angle), radius * math.sin(user_angle)
    ax.plot(ux, uy, "s", markersize=10, color="black")
    user_label_angle = label_lookup[f"user_id={sample_user_id}"]
    ulx, uly = radius * 1.35 * math.cos(user_label_angle), radius * 1.35 * math.sin(user_label_angle)
    ax.plot([ux * 1.05, ulx * 0.92], [uy * 1.05, uly * 0.92], color="gray", linewidth=0.7, linestyle="--")
    ax.text(ulx, uly, f"user_id={sample_user_id}", ha="center", va="center", fontsize=9)

    assigned = ring.get_node(sample_user_id)
    ax.set_title(f"Consistent Hash Ring\nuser_id={sample_user_id}  ->  {assigned}", fontsize=13)

    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.8, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()
    print(f"Saved diagram to {filename}")


if __name__ == "__main__":
    ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)
    draw_ring(ring, sample_user_id=5001, filename="hash_ring_diagram.png")