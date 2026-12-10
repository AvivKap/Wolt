from datetime import datetime

from fastapi.testclient import TestClient

from api import app, delivery_requests
from woltsys import DeliveryRequest


client = TestClient(app)


def print_response(response) -> None:
    """Print the status code and JSON response."""
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.json()}")
    print("-" * 60)


def main() -> None:
    """Demonstrate all Wolt API endpoints."""

    # 1. Add locations.
    print("\n===== ADD LOCATIONS =====")

    for location in ["A", "B", "C", "D", "E"]:
        response = client.post(
            "/locations",
            json={"name": location},
        )
        print_response(response)

    # 2. Add roads.
    print("\n===== ADD ROADS =====")

    roads = [
        ("A", "B", 4),
        ("A", "C", 2),
        ("C", "B", 1),
        ("B", "D", 5),
        ("C", "D", 8),
        ("D", "E", 2),
    ]

    for source, destination, distance in roads:
        response = client.post(
            "/roads",
            json={
                "source": source,
                "destination": destination,
                "distance": distance,
            },
        )
        print_response(response)

    # 3. Add drivers.
    print("\n===== ADD DRIVERS =====")

    response = client.post(
        "/drivers",
        json={"name": "Driver 1", "location": "A"},
    )
    print_response(response)

    response = client.post(
        "/drivers",
        json={"name": "Driver 2", "location": "D"},
    )
    print_response(response)

    # 4. Query the shortest path.
    print("\n===== QUERY SHORTEST PATH =====")

    response = client.get(
        "/path",
        params={"start": "A", "end": "D"},
    )
    print_response(response)

    # 5. Create a delivery request.
    delivery_requests[1] = DeliveryRequest(
        request_id=1,
        pickup_location="B",
        dropoff_location="E",
        created_at=datetime.now(),
    )

    # 6. Assign the delivery request.
    print("\n===== ASSIGN DELIVERY REQUEST =====")

    response = client.post("/assign/1")
    print_response(response)

    # 7. Test invalid requests.
    print("\n===== TEST ERROR HANDLING =====")

    print("Duplicate location:")
    response = client.post(
        "/locations",
        json={"name": "A"},
    )
    print_response(response)

    print("Road with a nonexistent destination:")
    response = client.post(
        "/roads",
        json={
            "source": "A",
            "destination": "Z",
            "distance": 5,
        },
    )
    print_response(response)

    print("Negative road distance:")
    response = client.post(
        "/roads",
        json={
            "source": "A",
            "destination": "B",
            "distance": -5,
        },
    )
    print_response(response)

    print("Driver at a nonexistent location:")
    response = client.post(
        "/drivers",
        json={"name": "Driver 3", "location": "Z"},
    )
    print_response(response)

    print("Unreachable destination:")
    response = client.get(
        "/path",
        params={"start": "E", "end": "A"},
    )
    print_response(response)

    print("Nonexistent delivery request:")
    response = client.post("/assign/999")
    print_response(response)

    print("Already assigned delivery request:")
    response = client.post("/assign/1")
    print_response(response)

    print("Invalid request body:")
    response = client.post("/locations", json={})
    print_response(response)


if __name__ == "__main__":
    main()