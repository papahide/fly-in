from pathlib import Path
import sys


class MapMenu:
    DIFFICULTY = ["easy", "medium", "hard", "challenger"]

    def __init__(self, maps: str) -> None:
        self.dir_maps = Path(maps)
        self.the_maps: list[str] = []
        self.map_number: int = 0

    def _get_maps(self) -> dict[Path, list[Path]]:
        smaps: dict[Path, list[Path]] = {}
        for name in self.DIFFICULTY:
            subf = self.dir_maps / name
            if subf.is_dir():
                files = [f for f in subf.glob("*.txt") if f.is_file()]
                smaps[subf] = sorted(files)
        return smaps

    def _show_menu(self, smaps: dict[Path, list[Path]]) -> None:
        self.the_maps = []
        i = 1
        for diff, files in smaps.items():
            print(f"\n{str(diff.name).capitalize()}:")
            for file in files:
                print(f"{i} - {file.stem}")
                self.the_maps.append(str(file))
                i += 1
        self.map_number = i - 1

    def _user_map_choice(self) -> str:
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
        smaps = self._get_maps()
        self._show_menu(smaps)
        return self._user_map_choice()
