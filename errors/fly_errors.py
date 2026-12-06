class FlyinError(Exception):
    pass


class ParsingError(FlyinError):
    pass


class Grapherror(FlyinError):
    pass


class SolutionError(FlyinError):
    pass
