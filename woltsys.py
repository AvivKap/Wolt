import graphfuncs
import errors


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
        if request.request_id in self.assigned_requests.keys():
            raise errors.RequestError(
                "Request already exists"
            )
        self.available = False
        self.assigned_requests[request.request_id] = request
        request.status = "assigned"

    def complete_request(self, request_id):
        if request_id not in self.assigned_requests.keys():
            raise errors.NoRequestError(
                f"This request does not exist"
            )
        self.available = True
        self.assigned_requests[request_id].status = "completed"
        del self.assigned_requests[request_id]

    def move_to(self, location: str):
        self.current_location = location


class Dispatcher:
    def __init__(
            self, drivers: list[Driver], road_network: graphfuncs.Graph
    ):
        self.drivers = drivers
        self.road_network = road_network
        self.path_finder = graphfuncs.PathFinder(self.road_network)

    def assign_request(self, request: DeliveryRequest):
        try:
            self.path_finder.shortest_distance(
                request.pickup_location,
                request.dropoff_location
            )
        except errors.NoPathError:
            request.status = "cancelled"
            raise
        closest_driver = None
        closest_distance = float("inf")
        for driver in self.drivers:
            if driver.available:  # Checking if the driver is available.
                try:
                    driver_distance = self.path_finder.shortest_distance(
                        driver.current_location, request.pickup_location
                    )
                except errors.NoPathError:
                    continue

                if driver_distance < closest_distance:
                    closest_driver = driver
                    closest_distance = driver_distance
        if closest_driver is None:
            request.status = "cancelled"
            raise errors.NoDriverError(
                "there is no driver available at this time"
            )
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
        # Uses list comprehension that finds all the assignments with the correct drive
        driver = next((driver for driver in self.drivers if driver.driver_id == driver_id), None)
        if driver is None:
            raise errors.NoDriverError(
                "this driver does not exist"
            )
        return driver.assigned_requests
