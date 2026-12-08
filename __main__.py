import planification as planif
import simulation as sim
import argparse
import parser
import errors
import sys
import graph
import drones
import display


def default_paths(arg_parser: argparse.ArgumentParser) -> None:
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


def create_drones(the_map: parser.MapData) -> dict[int, drones.DroneData]:
    return {i: drones.DroneData(i, the_map.start.name)
            for i in range(1, the_map.nb_drones + 1)}


def main() -> None:
    arg_parser = argparse.ArgumentParser(description="parser for fly-in")
    default_paths(arg_parser)
    args: argparse.Namespace = arg_parser.parse_args()
    output_file: str = args.output
    map_path: str = args.map_path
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
    drone_dict = create_drones(the_map)
    plan = planif.Planner(the_graph, route, drone_dict)
    drones_plan = plan.create_plan()
    try:
        simulation = sim.Simulator(drones_plan, drone_dict, the_graph)
        plan_moves = simulation.exec_simulation()
    except errors.FlyinError as err:
        print(f"Error simulating plan: \n{err}", file=sys.stderr)
        sys.exit(1)
    try:
        output = display.OutputWriter(plan_moves, output_file)
        output.execute_output()
    except errors.FlyinError as err:
        print(f"Output error: \n{err}", file=sys.stderr)
        sys.exit(1)
    print(f"Turnos: {len(output.plan_lines)}")


if __name__ == "__main__":
    main()
