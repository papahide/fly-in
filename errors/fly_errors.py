class FlyinError(Exception):
    pass


class ParsingError(FlyinError):
    pass


class GraphError(FlyinError):
    pass


class PathNotFoundError(FlyinError):
    pass


class BlockedEndpointError(PathNotFoundError):
    pass
