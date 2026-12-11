from graph import Graph
from parser import ZoneData, ZoneType
from .colors import Colors
from .output_gen import OutputWriter


class Visualization:
    """Display the simulation one turn at a time in the terminal.

    Draw zones with their drone counts, colors, coordinates, transits, and
    movement details, and allow keyboard navigation between turns.

    Attributes:
        graph: Map graph, including valid and blocked zones.
        plan: Planned positions for each drone on each turn.
        plan_moves: Movements made by the drones on each turn.
        max_turns: Number of simulated turns.
        all_zones: Valid and blocked zones to display.
        min_zone: Minimum x and y coordinates of the map.
        max_zone: Maximum x and y coordinates of the map.
        h_sep: Horizontal character spacing between zones.
        v_sep: Vertical character spacing between zones.
    """

    def __init__(self,
                 graph: Graph,
                 plan: dict[int, list[str]],
                 plan_moves: list[list[tuple[int, str]]]) -> None:
        """Create a visualization for a graph, plan, and turn movements.

        Args:
            graph: Map graph to display.
            plan: Planned positions for each drone.
            plan_moves: Movements made by the drones on each turn.
        """
        self.graph = graph
        self.plan = plan
        self.plan_moves = plan_moves
        self.max_turns: int = len(plan_moves)
        self.all_zones: list[ZoneData] = []
        self.min_zone: tuple[int, int] = (0, 0)
        self.max_zone: tuple[int, int] = (0, 0)
        self._map_edges()
        self.h_sep = 8
        self.v_sep = 3

    def _drone_count(self, t: int) -> dict[str, int]:
        """Count drones at each position during a turn.

        Keep delivered drones counted at the end zone.

        Args:
            t: Turn whose drone positions to count.

        Returns:
            A mapping from each position to its drone count.
        """
        accounts: dict[str, int] = {}
        for positions in self.plan.values():
            i = min(t, len(positions) - 1)
            position = positions[i]
            accounts[position] = accounts.get(position, 0) + 1
        return accounts

    def _map_edges(self) -> None:
        """Find the minimum and maximum coordinates of all zones.

        Include blocked zones when calculating the map boundaries.
        """
        self.all_zones = (list(self.graph.valid_zones.values()) +
                          list(self.graph.blocked_zones.values()))
        min_zone_x = min(zone.pos_x for zone in self.all_zones)
        max_zone_x = max(zone.pos_x for zone in self.all_zones)
        min_zone_y = min(zone.pos_y for zone in self.all_zones)
        max_zone_y = max(zone.pos_y for zone in self.all_zones)
        self.min_zone = (min_zone_x, min_zone_y)
        self.max_zone = (max_zone_x, max_zone_y)

    def _create_empty_grid(self) -> list[list[str]]:
        """Create a grid filled with spaces for drawing the map.

        Returns:
            A two-dimensional character grid.
        """
        box_width = len(str(len(self.plan))) + 2
        width = (self.max_zone[0] - self.min_zone[0]) * self.h_sep + box_width
        height = (self.max_zone[1] - self.min_zone[1]) * self.v_sep + 1
        return [[" "] * width for _ in range(height)]

    @staticmethod
    def _place_text_in_grid(grid: list[list[str]],
                            row: int,
                            column: int,
                            text: str) -> None:
        """Write text into a grid one character at a time.

        Args:
            grid: Character grid to update.
            row: Row where the text starts.
            column: Column where the text starts.
            text: Text to write.
        """
        for (i, c) in enumerate(text):
            grid[row][column + i] = c

    def _place_zones(self, grid: list[list[str]], t: int) -> None:
        """Place colored zone labels and drone counts on the map grid.

        Show blocked zones as ``[X]`` and invert the y-axis so higher y
        coordinates appear above lower ones.

        Args:
            grid: Character grid on which to place the zones.
            t: Turn whose drone counts to display.
        """
        count = self._drone_count(t)
        for zone in self.all_zones:
            zone_color = Colors.ALL_COLORS.get(zone.color or "", "")
            column = (zone.pos_x - self.min_zone[0]) * self.h_sep
            row = (self.max_zone[1] - zone.pos_y) * self.v_sep
            if zone.z_type is ZoneType.BLOCKED:
                text = "[X]"
            else:
                text = f"[{count.get(zone.name, 0)}]"
            self._place_text_in_grid(grid, row, column, text)
            grid[row][column] = zone_color + "["
            grid[row][column + len(text) - 1] = "]" + Colors.RESET

    def _print_grid(self, grid: list[list[str]]) -> None:
        """Print each row of the map grid."""
        for row in grid:
            print("".join(row))

    def _print_caption(self) -> None:
        """Print the colored zone names and their coordinates."""
        caption: list[str] = []
        for zone in self.all_zones:
            zone_color = Colors.ALL_COLORS.get(zone.color or "", "")
            text = (zone_color +
                    zone.name +
                    Colors.RESET +
                    f" ({zone.pos_x}, {zone.pos_y})")
            caption.append(text)
        print()
        print(" | ".join(caption))

    def _print_turn(self, t: int) -> None:
        """Draw a turn's map, transits, and zone legend.

        Args:
            t: Turn to display.
        """
        print(f"\nTurn {t}:\n")
        grid = self._create_empty_grid()
        self._place_zones(grid, t)
        self._print_grid(grid)
        for (pos, numb) in self._drone_count(t).items():
            if "-" in pos:
                print(f"\nIn transit {pos}: {numb}")
        self._print_caption()

    def run_visualization(self) -> None:
        """Run the interactive, turn-by-turn terminal visualization.

        Show each turn's movements and the total at the end. Press D to move
        forward, A to move backward, and E or Ctrl+D to exit.
        """
        turn = 0
        output = OutputWriter(self.plan_moves, "", self.graph)
        moves = output.plan_colored_lines
        while True:
            print("\033[2J\033[H", end="")
            print()
            self._print_turn(turn)
            if turn > 0:
                print(f"\nMoves: {moves[turn - 1]}")
            if turn == self.max_turns:
                print("\nAll drones delivered. "
                      f"Total turns: {self.max_turns}")
            print("\nUsage:")
            print("\nD: Next | A: Previous | E: Exit")
            try:
                user = input("\nChoice: ").strip().lower()
            except EOFError:
                return
            if user == "d" and turn < self.max_turns:
                turn += 1
            elif user == "a" and turn > 0:
                turn -= 1
            elif user == "e":
                return
