import argparse
import parser
import errors
import sys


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


def main() -> None:
    arg_parser = argparse.ArgumentParser(description="parser for fly-in")
    default_paths(arg_parser)
    args: argparse.Namespace = arg_parser.parse_args()
    output: str = args.output
    map_path: str = args.map_path
    map_parser = parser.MapParser(map_path)
    try:
        map_file_lines: list[str] = map_parser.open_map_file()
        the_map: parser.MapData = map_parser.save_map_data(map_file_lines)
    except errors.ParsingError as err:
        print(f"Error creating map: \n{err}", file=sys.stderr)
        sys.exit(1)
        output
    print(the_map)


if __name__ == "__main__":
    main()
