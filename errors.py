"""
In this file there are custom errors
"""


class LocationExistsError(Exception):
    """Raised when a location already exists."""

    pass


class RoadExistError(Exception):
    """Raised when trying to create an already existing road"""

    pass


class RequestError(Exception):
    """Raised when there is an error with a request"""


class LocationDoesNotExistError(Exception):
    """Raised when a location does no exist"""

    pass


class RoadNotExistError(Exception):
    """Raised when a road does not exist"""

    pass


class NegativeDistanceError(Exception):
    """Raised when distance entered is negative"""

    pass


class NoPathError(Exception):
    """Raised when there is no path between two points"""

    pass

class BlockError(Exception):
    """Raised if a road can not be blocked or unblocked"""

    pass


class NoRequestError(Exception):
    """Raised when a request does not exist"""

    pass


class NoDriverError(Exception):
    """Raised if there is no available driver"""

    pass

