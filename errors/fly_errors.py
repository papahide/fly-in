class FlyinError(Exception):
    """Provide the base exception for all project-specific errors.

    Catch this exception to handle any error raised by the project.
    """

    pass


class ParsingError(FlyinError):
    """Report an unreadable or invalid map file."""

    pass


class GraphError(FlyinError):
    """Report a missing or blocked zone queried in the graph."""

    pass


class PathNotFoundError(FlyinError):
    """Report that no path exists from start to end."""

    pass


class BlockedEndpointError(PathNotFoundError):
    """Report a blocked start or end zone.

    This is a specific case of PathNotFoundError.
    """

    pass


class SimulationError(FlyinError):
    """Report a plan that violates movement or capacity rules."""

    pass


class OutputError(FlyinError):
    """Report a failure while generating output."""

    pass


class OutputWriterError(OutputError):
    """Report a failure while writing the output file."""

    pass
