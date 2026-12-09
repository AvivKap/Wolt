from datetime import datetime

import woltsys
import graphfuncs


def main() -> None:
    """Simulate a delivery dispatch system."""
    graph = graphfuncs.Graph()

    # Create locations.
    for location in ["A", "B", "C", "D", "E"]:
        graph.add_location(location)

    # Create directed roads.
    graph.add_road("A", "B", 4)
    graph.add_road("A", "C", 2)
    graph.add_road("C", "B", 1)
    graph.add_road("B", "D", 5)
    graph.add_road("C", "D", 8)
    graph.add_road("D", "E", 2)

    # Create drivers.
    driver1 = woltsys.Driver(1, "Driver 1", "A")
    driver2 = woltsys.Driver(2, "Driver 2", "D")

    drivers = [driver1, driver2]

    # Create dispatcher.
    dispatcher = woltsys.Dispatcher(drivers, graph)

    # Create delivery request.
    request = woltsys.DeliveryRequest(
        request_id=1,
        pickup_location="B",
        dropoff_location="E",
        created_at=datetime.now(),
    )

    # Assign the delivery request.
    dispatcher.assign_request(request)

    # Find the selected driver.
    selected_driver = next(
        (
            driver for driver in drivers
            if request.request_id in driver.assigned_requests
        ),
        None,
    )

    if selected_driver is None:
        print("No driver was assigned.")
        return

    # Calculate routes.
    pickup_path = dispatcher.path_finder.shortest_path(
        selected_driver.current_location,
        request.pickup_location,
    )

    delivery_path = dispatcher.path_finder.shortest_path(
        request.pickup_location,
        request.dropoff_location,
    )

    # Calculate total distance.
    pickup_distance = dispatcher.path_finder.shortest_distance(
        selected_driver.current_location,
        request.pickup_location,
    )

    delivery_distance = dispatcher.path_finder.shortest_distance(
        request.pickup_location,
        request.dropoff_location,
    )

    total_distance = pickup_distance + delivery_distance

    # Display results.
    print(f"Selected driver: {selected_driver.name}")
    print(f"Pickup route: {pickup_path}")
    print(f"Delivery route: {delivery_path}")
    print(f"Total distance: {total_distance}")


if __name__ == "__main__":
    main()



