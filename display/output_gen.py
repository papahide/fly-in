import pathlib
import errors


class OutputWriter:
    def __init__(self,
                 plan_moves: list[list[tuple[int, str]]],
                 output_file: str) -> None:
        self.plan_moves = plan_moves
        self.output_file = output_file
        self.plan_lines = self._format_plan()
        self.output_dir = pathlib.Path("output")

    def _format_plan(self) -> list[str]:
        formatted: list[str] = []
        for turn in self.plan_moves:
            formatted.append(" ".join(f"D{drone}-{location}"
                                      for drone, location in turn))
        return formatted

    def _create_output(self) -> None:
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
            with open(self.output_dir / self.output_file, "w") as f:
                for line in self.plan_lines:
                    f.write(line + "\n")
        except OSError as err:
            raise errors.OutputWriterError(f"Error writing "
                                           f"output file: {err}") from err

    def _print_output_on_terminal(self) -> None:
        for line in self.plan_lines:
            print(line)

    def execute_output(self) -> None:
        self._print_output_on_terminal()
        self._create_output()
