from . import map_structs as struct
import errors


class MapParser:
    """Read and validate a map file, then build its MapData.

    Attributes:
        map_file: Path to the map file.
        nb_drones: Validated drone count, or None before parsing.
        start: Validated start zone, or None before parsing.
        end: Validated end zone, or None before parsing.
        zones: Validated zones indexed by name.
        connections: Validated connections in file order.
        connection_bag: Unordered zone-pair keys used to detect duplicates,
            including reversed declarations such as a-b and b-a.
    """

    def __init__(self, file: str) -> None:
        """Create a parser for a map file.

        Args:
            file: Path to the map file.
        """
        self.map_file = file
        self.nb_drones: int | None = None
        self.start: struct.ZoneData | None = None
        self.end: struct.ZoneData | None = None
        self.zones: dict[str, struct.ZoneData] = {}
        self.connections: list[struct.ConnectionData] = []
        self.connection_bag: set[frozenset[str]] = set()

    def open_map_file(self) -> list[str]:
        """Read the map file and return its lines.

        Returns:
            The contents of the map file as a list of lines.

        Raises:
            ParsingError: If the file cannot be opened or decoded as UTF-8.
        """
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
        """Validate and store the drone count, allowing it to be set once.

        Args:
            nb_drones: Drone count from the map file.
            line_nb: Line containing the drone count.

        Raises:
            ParsingError: If the count is invalid or was already declared.
        """
        drones = self.to_integer(nb_drones, "nb_drones", line_nb)
        if self.nb_drones is not None:
            raise errors.ParsingError(f"Error on line {line_nb}: "
                                      "nb_drones can't be declared "
                                      "several times.")
        self.nb_drones = drones

    @staticmethod
    def to_integer(value: str, name: str, line_nb: int) -> int:
        """Parse a positive integer value.

        Args:
            value: Text to parse as an integer.
            name: Name of the field being parsed.
            line_nb: Line containing the value.

        Returns:
            The parsed positive integer.

        Raises:
            ParsingError: If the value is not a positive integer.
        """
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
        """Split and validate a key-value string.

        Args:
            data: String containing the key and value.
            separator: Character separating the key from the value.
            line_nb: Line containing the string.
            expected: Format to show if the string is invalid.

        Returns:
            The key and trimmed value.

        Raises:
            ParsingError: If the string does not match the expected format.
        """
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
        """Create the default zone type, capacity, and color values.

        Returns:
            The default zone type, drone capacity, and color.
        """
        zone: struct.ZoneType = struct.ZoneType.NORMAL
        max_drones: int | None = 1
        color: str | None = None
        return zone, max_drones, color

    @staticmethod
    def parse_metadata_block(value: str,
                             line_nb: int) -> tuple[str, str]:
        """Separate map data from its optional ``[...]`` metadata block.

        Args:
            value: Map data with an optional metadata block.
            line_nb: Line containing the data.

        Returns:
            The trimmed data and metadata contents.

        Raises:
            ParsingError: If the metadata block is malformed or empty.
        """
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
                          is_endpoint: bool,
                          line_nb: int) -> tuple[struct.ZoneType,
                                                 int | None,
                                                 str | None]:
        """Validate and convert zone metadata into structured values.

        Args:
            metadata: Metadata text to process.
            is_endpoint: Whether the zone is a start or end zone.
            line_nb: Line containing the metadata.

        Returns:
            The zone type, drone capacity, and color.

        Raises:
            ParsingError: If metadata is duplicated or has an invalid key
                or value.
        """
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
                    if is_endpoint:
                        continue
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
        """Validate zone data and create a ZoneData instance.

        Args:
            value: Zone declaration and optional metadata.
            line_nb: Line containing the declaration.
            key: Map field identifying the zone's role.

        Returns:
            The validated zone data.

        Raises:
            ParsingError: If the zone declaration or its metadata is invalid.
        """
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
        is_endpoint: bool = key in ("start_hub", "end_hub")
        z_type, max_drones, color = self._process_metadata(metadata,
                                                           is_endpoint,
                                                           line_nb)
        if key in ("start_hub", "end_hub"):
            max_drones = None
        return struct.ZoneData(name, x, y, z_type, color, max_drones)

    def _validate_dup_zones(self,
                            value: str,
                            i: int,
                            key: str) -> struct.ZoneData:
        """Create a zone, reject duplicate names, and store it.

        Args:
            value: Zone declaration and optional metadata.
            i: Line containing the declaration.
            key: Map field identifying the zone's role.

        Returns:
            The validated zone data.

        Raises:
            ParsingError: If the zone is invalid or its name already exists.
        """
        z = self._return_zone(value, i, key)
        if z.name in self.zones:
            raise errors.ParsingError(f"Error on line {i} "
                                      f"{z.name} already exists.")
        self.zones[z.name] = z
        return z

    def _parse_connection_data(self,
                               data: str,
                               line_nb: int) -> tuple[str, str]:
        """Validate connection syntax and extract its two zone names.

        Args:
            data: Connection declaration without metadata.
            line_nb: Line containing the declaration.

        Returns:
            The names of the two connected zones.

        Raises:
            ParsingError: If the connection syntax is invalid.
        """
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
        """Validate and parse a connection's capacity metadata.

        Args:
            metadata: Connection metadata to parse.
            line_nb: Line containing the metadata.

        Returns:
            The positive maximum link capacity.

        Raises:
            ParsingError: If the metadata name or capacity is invalid.
        """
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
        """Check that both connected zones exist and are distinct.

        Args:
            zone_a: Name of the first zone.
            zone_b: Name of the second zone.
            line_nb: Line containing the connection.

        Raises:
            ParsingError: If either zone is unknown or both names are equal.
        """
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
        """Validate a connection declaration and create its data object.

        Args:
            value: Connection declaration and optional metadata.
            line_nb: Line containing the declaration.

        Returns:
            The validated connection data.

        Raises:
            ParsingError: If the connection, its zones, or its metadata is
                invalid, or if the connection was already declared.
        """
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
        """Parse map lines and validate their order and required fields.

        Ignore comments and blank lines while validating each declaration.

        Args:
            file_content: Lines read from the map file.

        Returns:
            The validated MapData object.

        Raises:
            ParsingError: If the map is invalid. Line-specific errors include
                the line number and cause, as required by the subject.
        """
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
