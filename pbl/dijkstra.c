// Reverted to simple CLI (no menu)
#include <stdio.h>
#include <limits.h>
#include <stdbool.h>

#define INF INT_MAX

static int select_min_distance_vertex(int num_vertices, const int dist[], const bool visited[]) {
	int min_index = -1;
	int min_value = INF;

	for (int v = 0; v < num_vertices; v++) {
		if (!visited[v] && dist[v] < min_value) {
			min_value = dist[v];
			min_index = v;
		}
	}

	return min_index;
}

static void print_path(int parent[], int target) {
	if (parent[target] == -1) {
		printf("%d", target);
		return;
	}
	print_path(parent, parent[target]);
	printf(" -> %d", target);
}

static void dijkstra(int num_vertices, int graph[num_vertices][num_vertices], int source) {
	int dist[num_vertices];
	bool visited[num_vertices];
	int parent[num_vertices];

	for (int i = 0; i < num_vertices; i++) {
		dist[i] = INF;
		visited[i] = false;
		parent[i] = -1;
	}

	dist[source] = 0;

	for (int count = 0; count < num_vertices - 1; count++) {
		int u = select_min_distance_vertex(num_vertices, dist, visited);
		if (u == -1) {
			break; // Remaining vertices are unreachable
		}
		visited[u] = true;

		for (int v = 0; v < num_vertices; v++) {
			if (!visited[v] && graph[u][v] != INF && dist[u] != INF) {
				int candidate = dist[u] + graph[u][v];
				if (candidate < dist[v]) {
					dist[v] = candidate;
					parent[v] = u;
				}
			}
		}
	}

	printf("Shortest distances from source %d:\n", source);
	for (int v = 0; v < num_vertices; v++) {
		if (dist[v] == INF) {
			printf("to %d: INF (unreachable)\n", v);
		} else {
			printf("to %d: %d\n", v, dist[v]);
		}
	}

	printf("\nPaths from source %d:\n", source);
	for (int v = 0; v < num_vertices; v++) {
		printf("to %d: ", v);
		if (dist[v] == INF) {
			printf("no path\n");
		} else {
			print_path(parent, v);
			printf("\n");
		}
	}
}

int main(void) {
	int n;
	printf("Enter number of vertices: ");
	if (scanf("%d", &n) != 1 || n <= 0) {
		fprintf(stderr, "Invalid number of vertices.\n");
		return 1;
	}

	// Read adjacency matrix. Use 0 or a negative number for no edge.
	// For weighted graphs with non-negative weights.
	int graph[n][n];
	printf("Enter adjacency matrix (use 0 for no edge; diagonal should be 0):\n");
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			long long w;
			if (scanf("%lld", &w) != 1) {
				fprintf(stderr, "Invalid weight input.\n");
				return 1;
			}
			if (i == j) {
				graph[i][j] = 0;
			} else if (w <= 0) {
				graph[i][j] = INF; // no edge
			} else if (w > INT_MAX) {
				fprintf(stderr, "Weight too large for int.\n");
				return 1;
			} else {
				graph[i][j] = (int)w;
			}
		}
	}

	int source;
	printf("Enter source vertex (0..%d): ", n - 1);
	if (scanf("%d", &source) != 1 || source < 0 || source >= n) {
		fprintf(stderr, "Invalid source vertex.\n");
		return 1;
	}

	dijkstra(n, graph, source);
	return 0;
}

