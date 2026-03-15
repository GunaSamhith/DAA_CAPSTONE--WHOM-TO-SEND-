from flask import Flask, render_template, request, jsonify
import heapq

app = Flask(__name__)

# -----------------------------
# DIJKSTRA SHORTEST PATH
# -----------------------------
def shortest_path(graph, start, goal):

    queue = [(0, start, [])]
    visited = set()

    while queue:

        cost, node, path = heapq.heappop(queue)

        if node in visited:
            continue

        visited.add(node)
        path = path + [node]

        if node == goal:
            return path

        for neighbor in graph[node]:
            heapq.heappush(queue, (cost + 1, neighbor, path))

    return None


# -----------------------------
# STATELESS FORWARDING
# -----------------------------
def forward_packet(graph, current, destinations, logs):

    if not destinations:
        return

    partition = {}

    # determine next hop for each destination
    for d in destinations:

        path = shortest_path(graph, current, d)

        if not path or len(path) < 2:
            continue

        next_hop = path[1]

        if next_hop not in partition:
            partition[next_hop] = []

        partition[next_hop].append(d)

    # forward packets
    for next_hop, dest_list in partition.items():

        header = {"destinations": dest_list}

        logs.append({
            "link": f"{current} → {next_hop}",
            "header": header
        })

        # recursive forwarding
        forward_packet(graph, next_hop, dest_list, logs)


# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run():

    data = request.get_json()

    graph = data["graph"]
    source = data["source"]
    destinations = data["destinations"]

    logs = []

    forward_packet(graph, source, destinations, logs)

    return jsonify(logs)


# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)