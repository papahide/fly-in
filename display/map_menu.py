from pathlib import Path
import sys


class MapMenu:
    """Display numbered maps by difficulty and return the selected path.

    Attributes:
        DIFFICULTY: Difficulty categories in menu display order.
        dir_maps: Root folder containing the difficulty folders.
        the_maps: Map paths in the same order as their menu numbers.
        map_number: Highest map number shown in the menu.
    """

    DIFFICULTY = ["easy", "medium", "hard", "challenger"]

    def __init__(self, maps: str) -> None:
        """Create a map menu for a maps folder.

        Args:
            maps: Path to the folder containing difficulty folders.
        """
        self.dir_maps = Path(maps)
        self.the_maps: list[str] = []
        self.map_number: int = 0

    def _get_maps(self) -> dict[Path, list[Path]]:
        """Find sorted text maps in each existing difficulty folder.

        Skip difficulty folders that do not exist.

        Returns:
            A mapping from existing difficulty folders to their map files.
        """
        smaps: dict[Path, list[Path]] = {}
        for name in self.DIFFICULTY:
            subf = self.dir_maps / name
            if subf.is_dir():
                files = [f for f in subf.glob("*.txt") if f.is_file()]
                smaps[subf] = sorted(files)
        return smaps

    def _show_menu(self, smaps: dict[Path, list[Path]]) -> None:
        """Print maps with continuous numbering and populate their paths.

        Args:
            smaps: Difficulty folders and their map files.
        """
        self.the_maps = []
        i = 1
        for diff, files in smaps.items():
            print(f"\n{diff.name.capitalize()}:")
            for file in files:
                print(f"{i} - {file.stem}")
                self.the_maps.append(str(file))
                i += 1
        self.map_number = i - 1

    def _user_map_choice(self) -> str:
        """Prompt until the user enters a valid map number.

        Ctrl+D exits the program.

        Returns:
            The path of the selected map.
        """
        while True:
            try:
                option = int(input("\nChoose a map: "))
                if option > self.map_number or option < 1:
                    raise ValueError
                else:
                    return self.the_maps[option - 1]
            except ValueError:
                print("\nError: You must choose a valid map")
            except EOFError:
                sys.exit(0)

    def choose_map(self) -> str:
        """Display available maps and return the selected map path.

        Returns:
            The path of the selected map.
        """
        smaps = self._get_maps()
        self._show_menu(smaps)
        if not self.the_maps:
            print("\nError: No maps found.", file=sys.stderr)
            sys.exit(1)
        return self._user_map_choice()
