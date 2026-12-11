from graph import Graph
from .colors import Colors
import pathlib
import errors


class OutputWriter:
    """Generate, print, and save the simulation output.

    Print the subject-formatted plan with colors and save it without colors
    in a file under ``output/``.

    Attributes:
        plan_moves: Drone movements for each turn.
        output_file: Name of the output file.
        graph: Map graph used to look up zone colors.
        plan_lines: Uncolored lines written to the output file.
        plan_colored_lines: Colored lines printed and used by visualization.
        output_dir: Directory where the output file is saved.
    """

    def __init__(self,
                 plan_moves: list[list[tuple[int, str]]],
                 output_file: str,
                 graph: Graph) -> None:
        """Create an output writer for a plan and its map graph.

        Args:
            plan_moves: Drone movements for each turn.
            output_file: Name of the output file.
            graph: Map graph used to look up each zone's color.
        """
        self.plan_moves = plan_moves
        self.output_file = output_file
        self.graph = graph
        self.plan_lines = self._format_plan()
        self.plan_colored_lines = self._format_plan_color()
        self.output_dir = pathlib.Path("output")

    def _format_plan_color(self) -> list[str]:
        """Color zones with their map colors and leave transits uncolored.

        Returns:
            The colored output lines, one for each turn.
        """
        formatted: list[str] = []
        for turn in self.plan_moves:
            position: list[str] = []
            for drone, location in turn:
                if "-" in location:
                    position.append(f"D{drone}-{location}")
                else:
                    zone = self.graph.get_zone(location)
                    color = Colors.ALL_COLORS.get(zone.color or "", "")
                    position.append(f"D{drone}-"f"{color}"
                                    f"{location}{Colors.RESET}")
            formatted.append(" ".join(position))
        return formatted

    def _format_plan(self) -> list[str]:
        """Format each turn as space-separated ``D<ID>-<location>`` entries.

        Returns:
            One uncolored output line for each turn.
        """
        formatted: list[str] = []
        for turn in self.plan_moves:
            formatted.append(" ".join(f"D{drone}-{location}"
                                      for drone, location in turn))
        return formatted

    def _create_output(self) -> None:
        """Create the output directory if needed and write the uncolored plan.

        Raises:
            OutputWriterError: If the directory or output file cannot be
                created or written.
        """
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            with open(self.output_dir / self.output_file, "w") as f:
                for line in self.plan_lines:
                    f.write(line + "\n")
        except OSError as err:
            raise errors.OutputWriterError(f"Error writing "
                                           f"output file: {err}") from err

    def _print_output_on_terminal(self) -> None:
        """Print the colored plan to the terminal."""
        for line in self.plan_colored_lines:
            print(line)

    def execute_output(self) -> None:
        """Print the colored plan, then save the uncolored plan.

        Raises:
            OutputWriterError: If the output file cannot be created or written.
        """
        self._print_output_on_terminal()
        self._create_output()
