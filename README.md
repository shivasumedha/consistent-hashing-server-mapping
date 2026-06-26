# 🔗 Consistent Hashing for Server Mapping

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success)
![Difficulty](https://img.shields.io/badge/Difficulty-Hard-red)
![Module](https://img.shields.io/badge/Module-Load%20Balancing-orange)

> A Python implementation of a **Consistent Hashing Ring**, used to distribute users/keys across distributed servers — the same core technique behind Redis Cluster, CDNs, and DynamoDB partitioning.

---

## 📋 Task Overview

| Field | Detail |
|---|---|
| 🧑‍💻 Assigned To | Chigili Shiva Sumedha |
| 📌 Task Title | Implement Consistent Hashing for Server Mapping |
| 🗂️ Module | Load Balancing & Scheduling Algorithms |
| ⚙️ Difficulty | Hard |
| ⏱️ Duration | 4–5 Days |
| 👤 Reporting To | Nithin Goli |

---

## 🎯 Objective

Understand how **consistent hashing** distributes users across nodes — and why it's the standard solution for scalable distributed caching and load balancing.

## 💡 Why It Matters

Used in real-world distributed systems such as:
- 🟥 **Redis Cluster** — for sharding keys across nodes
- 🌐 **CDNs** — to route requests to the nearest/least-loaded server
- 🗄️ **DynamoDB / Cassandra** — for partitioning data across nodes

---

## ❓ The Problem

A naive approach maps users to servers using:

    node = hash(user_id) % number_of_servers

This breaks down the moment a server is added or removed — `number_of_servers` changes, and **almost every user gets reassigned**. In a caching system, that means a flood of cache misses and unnecessary data movement.

## ✅ The Solution — Consistent Hashing

Instead of `% N`, both **servers** and **users** are hashed onto points on a shared circular ring:

1. 🟢 Hash each server onto the ring (using multiple **virtual nodes** per server for even load distribution)
2. 🔵 Hash the incoming `user_id` onto the same ring
3. ➡️ Walk **clockwise** from the user's point — the first server reached owns that user
4. ➕ Adding/removing a server only affects the small arc of the ring near it — everyone else stays exactly where they were

---

## 🖼️ Hash Ring Diagram

![Hash Ring Diagram](hash_ring_diagram.png)

*Visual of 3 nodes placed on the ring, with `user_id=5001` resolving clockwise to `Node_2`.*

---

## 📂 Project Structure

    consistent_hashing/
    ├── consistent_hash.py      # Core ConsistentHashRing class + assign_user()
    ├── demo_remapping.py       # Proves minimal remapping vs naive % N hashing
    ├── draw_ring.py            # Generates hash_ring_diagram.png
    ├── hash_ring_diagram.png   # Visual deliverable
    ├── screenshots/            # Terminal output proof
    └── README.md

---

## 🚀 Usage

```python
from consistent_hash import ConsistentHashRing, assign_user
import json

ring = ConsistentHashRing(nodes=["Node_0", "Node_1", "Node_2"], virtual_nodes=100)

input_json = json.dumps({"user_id": 5001})
print(assign_user(ring, input_json))
# {"assigned_node": "Node_2"}
```

**Adding a node** (triggers only minimal remapping):

```python
ring.add_node("Node_3")
```

---

## 📊 Results — Acceptance Criteria Verification

Run `python demo_remapping.py` to reproduce these results.

### ✔️ Criterion 1: Users map consistently to nodes

    5 repeated lookups for user_id=5001: ['Node_2', 'Node_2', 'Node_2', 'Node_2', 'Node_2']
    PASS: consistent mapping confirmed

### ✔️ Criterion 2: Adding a node causes minimal remapping

| Method | Users Remapped (out of 10,000) |
|---|---|
| ❌ Naive `hash % N` | **74.98%** |
| ✅ Consistent Hashing | **23.03%** *(theoretical ideal ≈ 25%)* |

> Consistent hashing remaps **~3x fewer users** than the naive approach when scaling the cluster.

### ⚖️ Load Distribution (across 3 nodes, 10,000 users)

| Node | Users | % |
|---|---|---|
| Node_0 | 3,687 | 36.9% |
| Node_1 | 3,163 | 31.6% |
| Node_2 | 3,150 | 31.5% |

---

## 📸 Screenshots

**Basic input/output:**

![<img width="1022" height="125" alt="Screenshot 2026-06-26 155527" src="https://github.com/user-attachments/assets/fbe7c29d-efd5-4926-9e72-20bf18fe521e" />
)

**Consistency & remapping proof:**

![<img width="1707" height="672" alt="Screenshot 2026-06-26 154003" src="https://github.com/user-attachments/assets/3633d407-6e12-45e4-b66e-825790b9dd60" />
)

![<img width="1918" height="997" alt="Screenshot 2026-06-26 154203" src="https://github.com/user-attachments/assets/de563c00-c16e-4ce0-b2dd-b38e98adbc0a" />
)

---

## 🧠 Key Concepts Learned

- 🔐 Hashing (SHA-256)
- 🔗 Consistent Hashing & Hash Rings
- 🧩 Virtual Nodes (replicas) for load balancing
- 🌍 Distributed Systems fundamentals
- 📉 Why minimal remapping matters at scale

---

## 👤 Author

**Chigili Shiva Sumedha**
Reporting to: Nithin Goli
