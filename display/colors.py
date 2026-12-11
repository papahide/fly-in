class Colors:
    """Translate map color names into ANSI escape codes for the terminal.

    Render color names absent from the mapping without color.

    Attributes:
        RESET: ANSI code that restores the terminal's default color.
        ALL_COLORS: Mapping from color names to ANSI escape codes.
    """

    RESET = "\033[0m"

    ALL_COLORS: dict[str, str] = {
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "purple": "\033[35m",
        "magenta": "\033[95m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "gray": "\033[90m",
        "orange": "\033[38;5;208m"
    }
