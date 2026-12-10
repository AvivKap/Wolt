import errors
from collections import defaultdict
from typing import Optional


class Graph:
    def __init__(self):
        self.locations_list = []
        self.roads_dict = {}
        self.blocked_roads = []

    def add_location(self, name: str) -> None:
        if name in self.locations_list:  # Raising an error if the location already exists
            raise errors.LocationExistsError(
                f"Location '{name}' already exists."
            )
        self.locations_list.append(name)

    def add_road(self, source: str, destination: str, distance: int) -> None:
        if source not in self.locations_list:  # Raising errors if the locations of the road don't exist
            raise errors.LocationDoesNotExistError(
                f"Location '{source} does not exist"
            )
        elif destination not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                f"location '{destination} does not exist"
            )
        if distance <= 0:  # Raising an error if the distance is negative
            raise errors.NegativeDistanceError(
                f"The distance must be positive!"
            )
        if (source, destination) in self.roads_dict.keys():
            raise errors.RoadExistError(
                "Road already exists"
            )
        self.roads_dict[(source, destination)] = distance

    def remove_road(self, source: str, destination: str) -> None:
        if source not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                f"Location '{source}' does not exist."
            )
        if destination not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                f"Location '{destination}' does not exist."
            )
        if (source, destination) not in self.roads_dict.keys():
            raise errors.RoadNotExistError(
                f"a road between {source} and {destination} does not exist"
            )
        del self.roads_dict[(source, destination)]
        if (source, destination) in self.blocked_roads:
            self.blocked_roads.remove((source, destination))


    def get_neighbors(self, source: str) -> list:
        if source not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                "Location does not exist"
            )
        to_return = []
        for road in self.roads_dict:
            road_source = road[0]
            road_dest = road[1]
            if road_source == source \
                    and road_dest not in to_return \
                    and (road_source, road_dest) not in self.blocked_roads:
                to_return.append(road_dest)
        return to_return

    def block_road(self, source: str, destination: str) -> None:
        if (source, destination) in self.roads_dict.keys() \
                and (source, destination) not in self.blocked_roads:
            self.blocked_roads.append(
                (source, destination)
            )
        elif (source, destination) not in self.roads_dict.keys():
            raise errors.BlockError(
                f"The road does not exist"
            )
        else:
            raise errors.BlockError(
                "The road is already Blocked"
            )

    def unblock_road(self, source: str, destination: str) -> None:
        if (source, destination) in self.roads_dict.keys() \
                and (source, destination) in self.blocked_roads:
            self.blocked_roads.remove((source, destination))
        elif (source, destination) not in self.roads_dict.keys():
            raise errors.BlockError(
                "The road does not exist"
            )
        else:
            raise  errors.BlockError(
                "The road is not blocked"
            )


class PathFinder:

    def __init__(self, road_network: Graph):
        self.roads = road_network

    def closest_unvisited_node(
            self, distances: dict, unvisited: list
    ) -> Optional[str]:
        """This function gives us the node with the lowest distance that we haven't yet visited"""
        return min(
            unvisited,
            key=lambda node: distances[node],
            default=None
        )

    def dijkstra(self, source: str) -> defaultdict:
        """This function calculates Dijkstra algorithm"""
        distances = defaultdict(lambda: float("inf"))  # Creating a dict with default value of infinity.
        distances[source] = 0
        predecessors = {}

        unvisited = set(self.roads.locations_list)  # Setting unvisited as the set of all the nodes in the network.
        while unvisited:  # Running as long as there are unvisited nodes.
            u = self.closest_unvisited_node(distances, list(unvisited))  # Finding the closest node that is unvisited
            if distances[u] == float("inf"):
                break

            unvisited.remove(u)
            neighbors = self.roads.get_neighbors(u)
            # Finding all the unvisited neighbors of u
            unvisited_neighbors = unvisited.intersection(neighbors)
            for v in unvisited_neighbors:
                new_distance = distances[u] + self.roads.roads_dict[(u, v)]
                if new_distance < distances[v]:
                    distances[v] = new_distance
                    predecessors[v] = u
        return distances, predecessors

    def shortest_path(self, start: str, end: str) -> list:
        if start not in self.roads.locations_list \
                or end not in self.roads.locations_list:
            raise errors.LocationDoesNotExistError(
                f"The location {start} or {end} do not exist!"
            )
        distances, preds = self.dijkstra(start)
        if distances[end] == float("inf"):
            raise errors.NoPathError(
                f"No path exists between {start} and {end}"
            )
        shortest_path = [end]
        current_parent = end

        while current_parent != start:
            # Reconstruct the path
            current_parent = preds[current_parent]
            shortest_path.append(current_parent)
        shortest_path.reverse()
        return shortest_path  # Reversing the list to show the correct order.

    def shortest_distance(self, start: str, end: str) -> int:
        if start not in self.roads.locations_list or \
                end not in self.roads.locations_list:
            raise errors.LocationDoesNotExistError(
                f"{start} or {end} don't exist"
            )
        distance = self.dijkstra(start)[0][end]
        if distance == float("inf"):
            raise errors.NoPathError(
                f"No path exsts between {start} and {end}"
            )
        else:
            return distance
