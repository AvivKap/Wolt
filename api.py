from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import errors
from graphfuncs import Graph


app = FastAPI()
graph = Graph()


class LocationRequest(BaseModel):
    name: str


class RoadRequest(BaseModel):
    source: str
    destination: str
    distance: int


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