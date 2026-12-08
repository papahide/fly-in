from . import map_structs as struct
import errors


class MapParser:
    def __init__(self, file: str) -> None:
        self.map_file = file
        self.nb_drones: int | None = None
        self.start: struct.ZoneData | None = None
        self.end: struct.ZoneData | None = None
        self.zones: dict[str, struct.ZoneData] = {}
        self.connections: list[struct.ConnectionData] = []
        self.connection_bag: set[frozenset[str]] = set()

    def open_map_file(self) -> list[str]:
        try:
            with open(self.map_file, "r", encoding="utf-8") as file:
                content: list[str] = [line.strip("\n") for line in file]
        except (FileNotFoundError,
                PermissionError,
                IsADirectoryError,
                UnicodeDecodeError) as err:
            raise errors.ParsingError("Error opening "
                                      f"map file: {err}") from err
        return content

    def _save_drone_nb(self, nb_drones: str, line_nb: int) -> None:
        drones = self.to_integer(nb_drones, "nb_drones", line_nb)
        if self.nb_drones is not None:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "nb_drones can't be declared "
                                      "several times.")
        self.nb_drones = drones

    @staticmethod
    def to_integer(value: str, name: str, line_nb: int) -> int:
        try:
            intval: int = int(value)
            if intval <= 0:
                raise ValueError("must be positive")
        except ValueError as err:
            raise errors.ParsingError(f"Error on line {line_nb} "
                                      f"for {name}: {err}") from err
        return intval

    @staticmethod
    def separate_key_value(data: str,
                           separator: str,
                           line_nb: int,
                           expected: str) -> tuple[str, str]:
        key, sep, value = data.partition(separator)
        clean_value = value.strip()
        if not sep or not clean_value or not key or key != key.strip():
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "Format not allowed\n"
                                      f"    Allowed format: '{expected}'")
        return key, clean_value

    @staticmethod
    def set_default_metadata() -> tuple[struct.ZoneType,
                                        int | None,
                                        str | None]:
        zone: struct.ZoneType = struct.ZoneType.NORMAL
        max_drones: int | None = 1
        color: str | None = None
        return zone, max_drones, color

    @staticmethod
    def parse_metadata_block(value: str,
                             line_nb: int) -> tuple[str, str]:
        data, sep, metadata = value.partition("[")
        if sep and not metadata.endswith("]"):
            raise errors.ParsingError(f"Error on line: {line_nb}: "
                                      "Metadata declaration must "
                                      "end with ']'")
        metadata_value: str = metadata.removesuffix("]")
        if "]" in metadata_value:
            raise errors.ParsingError(f"Error on line: {line_nb}: "
                                      "Metadata can only end with "
                                      "one ']'")
        clean_metadata = metadata_value.strip()
        if sep and not clean_metadata.strip():
            raise errors.ParsingError(f"Error on line: {line_nb}: "
                                      "If metadata is declared, it "
                                      "can't be empty")
        clean_data = data.strip()
        return clean_data, clean_metadata

    def _process_metadata(self,
                          metadata: str,
                          line_nb: int) -> tuple[struct.ZoneType,
                                                 int | None,
                                                 str | None]:
        zone, max_drones, color = self.set_default_metadata()
        org_metadata: list[str] = metadata.split()
        processed: set[str] = set()
        for meta in org_metadata:
            key, value = self.separate_key_value(meta,
                                                 "=",
                                                 line_nb,
                                                 "type=value")
            if key in processed:
                raise errors.ParsingError(f"Error on line {line_nb}: "
                                          f"{key} already set.")
            processed.add(key)
            match key:
                case "zone":
                    try:
                        zone = struct.ZoneType(value)
                    except ValueError as err:
                        raise errors.ParsingError(f"Error on line {line_nb}: "
                                                  f"{err}\n"
                                                  "Unknown zone type.\n"
                                                  "Zone type must be: \n"
                                                  "    'normal',"
                                                  "    'blocked',"
                                                  "    'restricted' or"
                                                  "    'priority'") from err
                case "max_drones":
                    max_drones = self.to_integer(value,
                                                 "max_drones",
                                                 line_nb)
                case "color":
                    color = value
                case _:
                    raise errors.ParsingError(f"Error on line {line_nb}: "
                                              "Metadata can only be:\n"
                                              "    zone\n"
                                              "    max_drones\n"
                                              "    color\n")
        return zone, max_drones, color

    def _return_zone(self,
                     value: str,
                     line_nb: int,
                     key: str) -> struct.ZoneData:
        full_data, metadata = self.parse_metadata_block(value,
                                                        line_nb)
        data = full_data.split()
        if len(data) != 3:
            raise errors.ParsingError(f"Error on line: {line_nb}: "
                                      "Syntax error, zone must have "
                                      "exactly: \n"
                                      "<name> <x> <y>")
        if "-" in data[0]:
            raise errors.ParsingError(f"Error on line: {line_nb}: "
                                      "Syntax error, zone name can't "
                                      "contain '-'.")
        name: str = data[0]
        try:
            x: int = int(data[1])
            y: int = int(data[2])
        except ValueError as err:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      f"{err}") from err
        z_type, max_drones, color = self._process_metadata(metadata,
                                                           line_nb)
        if key in ("start_hub", "end_hub"):
            max_drones = None
        return struct.ZoneData(name, x, y, z_type, color, max_drones)

    def _validate_dup_zones(self,
                            value: str,
                            i: int,
                            key: str) -> struct.ZoneData:
        z = self._return_zone(value, i, key)
        if z.name in self.zones:
            raise errors.ParsingError(f"Error on line {i} "
                                      f"{z.name} already exists.")
        self.zones[z.name] = z
        return z

    def _parse_connection_data(self,
                               data: str,
                               line_nb: int) -> tuple[str, str]:
        if not data:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "Connection data does not exist.")
        zone_a, zone_b = self.separate_key_value(data,
                                                 "-",
                                                 line_nb,
                                                 "<zone1>-<zone2>")
        if "-" in zone_b:
            raise errors.ParsingError(f"Error on line {line_nb}: \n"
                                      "Connections must be between "
                                      "only 2 zones: <zone1>-<zone2>")
        if " " in zone_b:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "Invalid format. \n"
                                      "Format has to be exactly: "
                                      "<zone1>-<zone2> [metadata] "
                                      "<- (optional)")
        return zone_a, zone_b

    def _parse_connection_metadata(self,
                                   metadata: str,
                                   line_nb: int) -> int:
        mtd_name, metd_value = self.separate_key_value(metadata,
                                                       "=",
                                                       line_nb,
                                                       "<max_link_"
                                                       "capacity>"
                                                       "=<number>")
        if mtd_name != "max_link_capacity":
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "Syntax error, only metadata "
                                      "name allowed: max_link_capacity")
        met_int: int = self.to_integer(metd_value,
                                       mtd_name,
                                       line_nb)
        return met_int

    def _validate_connection_zones(self,
                                   zone_a: str,
                                   zone_b: str,
                                   line_nb: int) -> None:
        for zone in [zone_a, zone_b]:
            if zone not in self.zones:
                raise errors.ParsingError(f"Error on line {line_nb}: "
                                          f"{zone} not in the created zones")
        if zone_a == zone_b:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "Connection zones can't be "
                                      "the same")

    def _return_connection(self,
                           value: str,
                           line_nb: int) -> struct.ConnectionData:
        full_data, metadata = self.parse_metadata_block(value,
                                                        line_nb)
        zone_a, zone_b = self._parse_connection_data(full_data, line_nb)
        self._validate_connection_zones(zone_a, zone_b, line_nb)
        met_value: int = 1
        if metadata:
            met_value = self._parse_connection_metadata(metadata, line_nb)
        conn_item = frozenset((zone_a, zone_b))
        if conn_item in self.connection_bag:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "No double connections allowed.")
        self.connection_bag.add(conn_item)
        return struct.ConnectionData(zone_a, zone_b, met_value)

    def save_map_data(self, file_content: list[str]) -> struct.MapData:
        for i, line in enumerate(file_content, start=1):
            clean_line: str = line.strip()
            if clean_line.startswith("#") or not clean_line:
                continue
            key, value = self.separate_key_value(clean_line,
                                                 ":",
                                                 i,
                                                 "<type>: <value>")
            if key != "nb_drones" and self.nb_drones is None:
                raise errors.ParsingError(f"Error on line {i}: "
                                          "nb_drones must be the "
                                          "first argument to "
                                          "declare in map_file")
            match key:
                case "nb_drones":
                    self._save_drone_nb(value, i)
                case "start_hub":
                    if self.start is not None:
                        raise errors.ParsingError(f"Error on line {i} "
                                                  f"{key} already exists.")
                    z = self._validate_dup_zones(value, i, key)
                    self.start = z
                case "end_hub":
                    if self.end is not None:
                        raise errors.ParsingError(f"Error on line {i} "
                                                  f"{key} already exists.")
                    z = self._validate_dup_zones(value, i, key)
                    self.end = z
                case "hub":
                    self._validate_dup_zones(value, i, key)
                case "connection":
                    connection = self._return_connection(value, i)
                    self.connections.append(connection)
                case _:
                    raise errors.ParsingError(f"Error on line {i}\n"
                                              f"Unknown type: {key}\n"
                                              "Accepted values :\n"
                                              "    nb_drones\n"
                                              "    start_hub\n"
                                              "    end_hub\n"
                                              "    hub\n"
                                              "    connection\n")
        if self.start is None or self.end is None or self.nb_drones is None:
            raise errors.ParsingError("Map file error: All required fields "
                                      "have to exist. Required Fields: \n"
                                      "nb_drones: <data>\n"
                                      "start_hub: <data> [<metadata>]\n"
                                      "end_hub: <data> [<metadata>]")
        return struct.MapData(self.nb_drones,
                              self.start,
                              self.end,
                              self.zones,
                              self.connections)
