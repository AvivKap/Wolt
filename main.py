import errors


class Graph:
    def __init__(self):
        self.locations_list = []
        self.roads_list = []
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
        self.roads_list.append({"source": source,
                                "destination": destination, "distance": distance})

    def remove_road(self, source: str, destination: str) -> None:
        if source not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                f"Location '{source}' does not exist."
            )
        if destination not in self.locations_list:
            raise errors.LocationDoesNotExistError(
                f"Location '{destination}' does not exist."
            )
        # List comprehension to only keep roads where the source or destination is different from the requested road
        self.roads_list = [
            road for road in self.roads_list
            if not (
                    road["source"] == source
                    and road["destination"] == destination
            )
        ]

    def get_neighbors(self, source: str) -> list:
        to_return = []
        for road in self.roads_list:
            # check inf the source is the same and checking for duplicates in the neighbros
            if road["source"] == source \
                    and road["destination"] not in to_return:
                to_return.append(road["destination"])
        return to_return

    def block_road(self, source: str, destination: str) -> None:
        self.blocked_roads.append(
            {"source": source, "destination": destination}
        )

    def unblock_road(self, source: str, destination: str) -> None:
        self.blocked_roads = [
            road for road in self.roads_list
            if not (
                    road["source"] == source
                    and road["destination"] == destination
            )
        ]


def print_hi(name):
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


if __name__ == '__main__':
    print_hi('PyCharm')
