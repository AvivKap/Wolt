import errors
from collections import defaultdict
from typing import Optional
from datetime import datetime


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
        if distance < 0:  # Raising an error if the distance is negative
            raise errors.NegativeDistanceError(
                f"The distance must be non-negative!"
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
        del self.roads_dict[(source, destination)]

    def get_neighbors(self, source: str) -> list:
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
        self.blocked_roads.append(
            (source, destination)
        )

    def unblock_road(self, source: str, destination: str) -> None:
        self.blocked_roads.remove((source, destination))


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
        predcessors = {}

        unvisited = set(self.roads.locations_list)  # Setting unvisited as the set of all the nodes in the network.
        while unvisited:  # Running as long as there are unvisited nodes.
            u = self.closest_unvisited_node(distances, unvisited)  # Finding the closest node that is unvisited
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
                    predcessors[v] = u
        return distances, predcessors

    def shortest_path(self, start: str, end: str) -> list:
        preds = self.dijkstra(start)[1]
        shortest_path = [end]
        current_parent = end
        while current_parent != start:
            # Reconstruct the path
            current_parent = preds[current_parent]
            shortest_path.append(current_parent)
        shortest_path.reverse()
        return shortest_path  # Reversing the list to show the correct order.

    def shortest_distance(self, start: str, end: str) -> int:
        return self.dijkstra(start)[0][end]


class DeliveryRequest:
    def __init__(
            self, request_id, pickup_location, dropoff_location, created_at
    ):
        self.request_id = request_id
        self.pickup_location = pickup_location
        self.dropoff_location = dropoff_location
        self.created_at = created_at
        self.status = "pending"


class Driver:
    def __init__(
            self, driver_id, name: str, current_location=None
    ):
        self.driver_id = driver_id
        self.name = name
        self.current_location = current_location
        self.available = True
        self.assigned_requests = {}

    def assign_request(self, request: DeliveryRequest):
        self.available = False
        self.assigned_requests[request.request_id] = request

    def complete_request(self, request_id):
        self.available = True
        del self.assigned_requests[request_id]

    def move_to(self, location: str):
        self.current_location = location


class Dispatcher:
    def __init__(
            self, drivers: list[Driver], road_network: Graph
    ):
        self.active_requests = {}
        self.drivers = drivers
        self.road_network = road_network
        self.path_finder = PathFinder(self.road_network)

    def assign_request(self, request: DeliveryRequest):
        deliver_location = request.pickup_location
        closest_driver = None
        closest_distance = float("inf")
        for driver in self.drivers:
            if driver.available:  # Chekcing if the driver is available.
                driver_distance = self.path_finder.shortest_distance(
                    driver.current_location, request.pickup_location
                )
                if driver_distance < closest_distance:
                    closest_driver = driver
                    closest_distance = driver_distance
        closest_driver.assign_request(request)
        request.status = "assigned"


    def get_active_requests(self):
        active_requests = []
        for driver in self.drivers:
            if driver.assigned_requests:
                active_requests.append(
                    driver.assigned_requests
                )
        return active_requests

    def get_driver_assignment(self, driver_id):
        return self.drivers[driver_id].assigned_requests




def main() -> None:
    """Simulate a delivery dispatch system!!!"""
    graph = Graph()

    # Create locations.
    for location in ["A", "B", "C", "D", "E"]:
        graph.add_location(location)

    # Create roads.
    graph.add_road("A", "B", 4)
    graph.add_road("A", "C", 2)
    graph.add_road("C", "B", 1)
    graph.add_road("B", "D", 5)
    graph.add_road("C", "D", 8)
    graph.add_road("D", "E", 2)

    # Create drivers.
    driver1 = Driver(1, "Driver 1", "A")
    driver2 = Driver(2, "Driver 2", "D")

    drivers = [driver1, driver2]

    # Create dispatcher.
    dispatcher = Dispatcher(drivers, graph)

    # Create delivery request.
    request = DeliveryRequest(
        request_id=1,
        pickup_location="B",
        dropoff_location="E",
        created_at=datetime.now(),
    )

    # Calculate distances to the pickup location.
    print("Distances to pickup location:")

    for driver in drivers:
        distance = dispatcher.path_finder.shortest_distance(
            driver.current_location,
            request.pickup_location,
        )
        print(f"{driver.name}: {distance}")

    # Assign the delivery request.
    dispatcher.assign_request(request)

    # Display driver assignments.
    print("\nDriver assignments:")

    for driver in drivers:
        print(f"\n{driver.name}")
        print(f"Location: {driver.current_location}")
        print(f"Available: {driver.available}")
        print(f"Assigned requests: {list(driver.assigned_requests)}")

        if request.request_id in driver.assigned_requests:
            pickup_path = dispatcher.path_finder.shortest_path(
                driver.current_location,
                request.pickup_location,
            )

            delivery_path = dispatcher.path_finder.shortest_path(
                request.pickup_location,
                request.dropoff_location,
            )

            print(f"Pickup path: {pickup_path}")
            print(f"Delivery path: {delivery_path}")

    print(f"\nRequest status: {request.status}")


if __name__ == "__main__":
    main()



