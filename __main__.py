import planification as planif
import simulation as sim
import argparse
import parser
import errors
import sys
import graph
import drones
import display


def add_arguments(arg_parser: argparse.ArgumentParser) -> None:
    """Add the command-line arguments for the program.

    Args:
        arg_parser: The argument parser to configure.

    Returns:
        None.
    """
    arg_parser.add_argument(
        "--map-path",
        default="maps/easy/01_linear_path.txt",
        help="Path to the drone map to process"
    )
    arg_parser.add_argument(
        "--output",
        default="data_output.txt",
        help="Output file"
    )
    arg_parser.add_argument(
        "--visual",
        action="store_true",
        help="Use visual implementation"
    )


def create_drones(the_map: parser.MapData) -> dict[int, drones.DroneData]:
    """Create drone objects from the structured map data.

    Args:
        the_map: The structured map data.

    Returns:
        A dictionary mapping each drone ID to its drone data.
    """
    return {i: drones.DroneData(i, the_map.start.name)
            for i in range(1, the_map.nb_drones + 1)}


def run_simulation(map_path: str) -> tuple[list[list[tuple[int, str]]],
                                           graph.Graph,
                                           dict[int, list[str]]]:
    """Run the simulation for the map at the given path.

    Args:
        map_path: Path to the map configuration file.

    Returns:
        A tuple containing the drones' positions per turn, the map graph,
        and each drone's planned positions.

    Exits:
        Terminate the program with status 1 if a FlyinError occurs.
    """
    map_parser = parser.MapParser(map_path)
    try:
        map_file_lines: list[str] = map_parser.open_map_file()
        the_map: parser.MapData = map_parser.save_map_data(map_file_lines)
    except errors.FlyinError as err:
        print(f"Error creating map from file: \n{err}", file=sys.stderr)
        sys.exit(1)
    try:
        the_graph = graph.Graph(the_map)
    except errors.FlyinError as err:
        print(f"Error creating Graph: \n{err}", file=sys.stderr)
        sys.exit(1)
    try:
        path_finder = graph.PathFinder(the_graph)
        route = path_finder.find_path(the_graph.start, the_graph.end)
    except errors.FlyinError as err:
        print(f"Error finding solution path: \n{err}", file=sys.stderr)
        sys.exit(1)
    try:
        drone_dict = create_drones(the_map)
        plan = planif.Planner(the_graph, route, drone_dict)
        drones_plan = plan.create_plan()
    except errors.FlyinError as err:
        print(f"Error creating plan: \n{err}", file=sys.stderr)
        sys.exit(1)
    try:
        simulation = sim.Simulator(drones_plan, drone_dict, the_graph)
        plan_moves = simulation.exec_simulation()
    except errors.FlyinError as err:
        print(f"Error simulating plan: \n{err}", file=sys.stderr)
        sys.exit(1)
    return plan_moves, the_graph, drones_plan


def main() -> None:
    """Run the full program."""
    arg_parser = argparse.ArgumentParser(description="parser for fly-in")
    add_arguments(arg_parser)
    args: argparse.Namespace = arg_parser.parse_args()
    output_file: str = args.output
    map_path: str = args.map_path
    visual: bool = args.visual
    if not visual:
        plan_moves, the_graph, _ = run_simulation(map_path)
        try:
            output = display.OutputWriter(plan_moves, output_file, the_graph)
            output.execute_output()
        except errors.FlyinError as err:
            print(f"Output error: \n{err}", file=sys.stderr)
            sys.exit(1)
    else:
        menu = display.MapMenu("maps")
        plan_moves, the_graph, drones_plan = run_simulation(menu.choose_map())
        vis_display = display.Visualization(the_graph, drones_plan, plan_moves)
        vis_display.run_visualization()


if __name__ == "__main__":
    main()
