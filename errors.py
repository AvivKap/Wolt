"""
In this file there are custom errors
"""

class LocationExistsError(Exception):
    """Raised when a location already exists."""

    pass


class LocationDoesNotExistError(Exception):
    """Raised when a location does no exist"""

    pass

class RoadNotExistError(Exception):
    """Raised when a road does not exist"""

    pass

class NegativeDistanceError(Exception):
    """Raised when distance entered is negative"""

    pass