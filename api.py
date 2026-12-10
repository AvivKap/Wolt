from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import errors
from graphfuncs import Graph
from woltsys import Driver, Dispatcher, DeliveryRequest


app = FastAPI()
graph = Graph()
drivers = []
dispatcher = Dispatcher(drivers, graph)
delivery_requests: dict[int, DeliveryRequest] = {}

class LocationRequest(BaseModel):
    name: str


class RoadRequest(BaseModel):
    source: str
    destination: str
    distance: int


class DriverRequest(BaseModel):
    name: str
    location: str


@app.post("/locations", status_code=201)
def add_location(location: LocationRequest) -> dict:
    try:
        graph.add_location(location.name)
    except errors.LocationExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    return {
        "message": "Location added successfully",
        "name": location.name,
    }


@app.post("/roads", status_code=201)
def add_road(road: RoadRequest) -> dict:
    try:
        graph.add_road(
            road.source,
            road.destination,
            road.distance,
        )
    except errors.LocationDoesNotExistError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except errors.NegativeDistanceError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except errors.RoadExistError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    return {
        "message": "Road added successfully",
        "source": road.source,
        "destination": road.destination,
        "distance": road.distance,
    }


@app.post("/drivers", status_code=201)
def add_driver(driver: DriverRequest) -> dict:
    if driver.location not in graph.locations_list:
        raise HTTPException(
            status_code=404,
            detail=f"Location '{driver.location}' does not exist.",
        )

    driver_id = len(drivers) + 1

    new_driver = Driver(
        driver_id=driver_id,
        name=driver.name,
        current_location=driver.location,
    )

    drivers.append(new_driver)

    return {
        "message": "Driver added successfully",
        "driver_id": new_driver.driver_id,
        "name": new_driver.name,
        "location": new_driver.current_location,
        "available": new_driver.available,
    }


@app.get("/path", status_code=200)
def get_shortest_path(start: str, end: str) -> dict:
    try:
        path = dispatcher.path_finder.shortest_path(start, end)
        distance = dispatcher.path_finder.shortest_distance(start, end)

    except errors.LocationDoesNotExistError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except errors.NoPathError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    return {
        "path": path,
        "distance": distance,
    }


@app.post("/assign/{request_id}", status_code=200)
def assign_request(request_id: int) -> dict:
    if request_id not in delivery_requests:
        raise HTTPException(
            status_code=404,
            detail=f"Request '{request_id}' does not exist.",
        )

    request = delivery_requests[request_id]

    if request.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="Request is not pending.",
        )

    try:
        dispatcher.assign_request(request)

    except errors.NoPathError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    assigned_driver = next(
        (
            driver for driver in drivers
            if request_id in driver.assigned_requests
        ),
        None,
    )

    if assigned_driver is None:
        raise HTTPException(
            status_code=409,
            detail="No available driver can reach the pickup location.",
        )

    route_to_pickup = dispatcher.path_finder.shortest_path(
        assigned_driver.current_location,
        request.pickup_location,
    )

    route_to_dropoff = dispatcher.path_finder.shortest_path(
        request.pickup_location,
        request.dropoff_location,
    )

    return {
        "driver": assigned_driver.name,
        "route_to_pickup": route_to_pickup,
        "route_to_dropoff": route_to_dropoff,
    }