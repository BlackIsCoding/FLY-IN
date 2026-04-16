from typing import Any


class Parsing():
    """Parser for reading and validating map configuration files."""

    def __init__(self) -> None:
        """Initialize the Parsing class."""
        pass

    @staticmethod
    def metadata_parsing(metadata: str, line_nbr: int) -> dict:
        """Parse metadata string into a dictionary.

        Args:
            metadata (str): Metadata string enclosed in brackets.
            line_nbr (int): Line number in the source file.

        Returns:
            dict: Parsed metadata as key-value pairs.

        Raises:
            ValueError: If metadata format or values are invalid.
        """
        meta_keys = ['color', 'zone', 'max_drones']
        meta_config: dict[str, int | str | dict] = {}
        colors = ['red', 'blue', 'white', 'yellow', 'green', 'orange',
                  'black', 'brown', 'purple', 'cyan', 'gray']
        try:
            metadata = metadata[1:-1]
            meta = metadata.split()
        except Exception:
            raise ValueError(f"{line_nbr}- INVALID DATA IN METADATA")
        meta_strip = [m.strip() for m in meta]
        for m in meta_strip:
            try:
                key, value = m.split('=')
            except Exception:
                raise ValueError(f"{line_nbr}- INVALID METADATA FORMAT")
            key = key.strip()
            value = value.strip()
            if key not in meta_keys:
                raise ValueError(f"{line_nbr}- UNKNOWN KEY -> {m}")
            if key == 'zone':
                value = value.lower()
                zone_types = ['normal', 'blocked', 'restricted', 'priority']
                if value not in zone_types:
                    raise ValueError(f"{line_nbr}- UNVALID ZONE TYPE")
                else:
                    meta_config[key] = value
            elif key == 'max_drones':
                value = value.lower()
                try:
                    val = int(value)
                    if val <= 0:
                        raise ValueError()
                except Exception:
                    raise ValueError(
                        f'{line_nbr}- MAX DRONES IS NOT A POSITIVE INTEGER')
                meta_config[key] = val
            elif key == 'color':
                value = value.lower()
                if value not in colors:
                    raise ValueError(
                        f"{line_nbr}-UNSUPPORTED COLOR, PICK ONE OF THESE"
                        ": red, blue, white, yellow, green, orange, black")
                meta_config[key] = value
        return meta_config

    def zones_handling(self, value: str, line_nbr: int,
                       key: str, names: list) -> dict:
        """Parse and validate zone or hub definitions.

        Args:
            value (str): Raw value string from the file.
            line_nbr (int): Line number in the source file.
            key (str): Type of entry (e.g., hub, start_hub).
            names (list): List of already used names.

        Returns:
            dict: Parsed zone data including coordinates and optional metadata.

        Raises:
            ValueError: If format or values are invalid.
            ModuleNotFoundError: If metadata format is incorrect.
        """
        try:
            if '#' in value:
                value, _ = value.split(' #', 1)
            if '[' in value:
                main_part, meta_part = value.split('[', 1)
                meta_part = '[' + meta_part
            else:
                main_part = value
                meta_part = None
            store = main_part.split()
            if len(store) < 3:
                raise ValueError()
            elif len(store) > 3 and not meta_part:
                raise ModuleNotFoundError()
        except ModuleNotFoundError:
            raise ModuleNotFoundError(
                f"{line_nbr}- THE METADATA MUST BE IN "
                "THIS FORMAT [KEY=VALUE]")
        except Exception:
            raise ValueError(f"{line_nbr}- INVALID DATA FOR {key.upper()}")
        else:
            name, x, y = store[0], store[1], store[2]
            name = name.strip()
            x = x.strip()
            y = y.strip()
            if name in names:
                raise ValueError(
                    f"{line_nbr}- {key.upper()}'S NAME IS NOT AVAILABLE")
            if '-' in name or ' ' in name:
                raise ValueError(f"{line_nbr}- "
                                 f"{key.upper()}'S NAME SHOULDN'T INCLUDE "
                                 "DASHES OR SPACES")
            else:
                names.append(name)
            try:
                int_x = int(x)
                int_y = int(y)
            except Exception:
                raise ValueError(
                    f"{line_nbr}- {key.upper()}'S"
                    " COORDINATES AREN'T VALID")
            if meta_part is None:
                return {"name": name, "x": int_x, "y": int_y}
            else:
                meta_part = meta_part.strip()
                if not meta_part.startswith('[') or not \
                        meta_part.endswith(']'):
                    raise ValueError(
                        f"{line_nbr}- THE METADATA MUST BE IN "
                        "THIS FORMAT [KEY=VALUE]")
                meta_config = self.metadata_parsing(meta_part, line_nbr)
                return {"name": name, "x": int_x,
                        "y": int_y, "metadata": meta_config}

    def parsing(self, map: str) -> dict:
        """Parse a map configuration file into a structured dictionary.

        Args:
            map (str): Path to the map file.

        Returns:
            dict: Parsed configuration including hubs, connections,
                  and metadata.

        Raises:
            ValueError: If the file format or content is invalid.
        """
        with open(map) as m:
            content = m.readlines()
            if not content:
                raise ValueError("The map file is empty")
            valid_keys = ['nb_drones', 'start_hub', 'end_hub',
                          'hub', 'connection']
            meta_keys = ['color', 'zone', 'max_drones']
            keys_added: list[str] = []
            reserved_names: list[str] = []
            config: dict[str, Any] = {}
            line_number = 0
            hubs = 0
            connections = 0
            connections_dup = []
            for line in content:
                line_number += 1
                line = line.strip()
                if line.startswith('#'):
                    continue
                if not line:
                    continue
                try:
                    key, value = line.split(':', 1)
                except Exception:
                    raise ValueError(
                        f"{line_number}- THE LINE'S FORMAT SHOULD BE "
                        "KEY:VALUE!")
                else:
                    if '#' in key:
                        key, _ = key.split('#', 1)
                    key = key.strip().lower()
                    value = value.strip()
                    if key not in valid_keys:
                        raise ValueError(f"{line_number}- INVALID KEY !")
                    else:
                        if key == 'nb_drones':
                            if '#' in value:
                                try:
                                    first_half, _ = value.split('#', 1)
                                    value = first_half
                                    value = value.strip()
                                except Exception:
                                    pass
                            if not keys_added:
                                try:
                                    val = int(value)
                                    if val <= 0:
                                        raise ValueError()
                                    config[key] = val
                                    keys_added.append(key)
                                except Exception:
                                    raise ValueError(
                                        f"{line_number}- THE DRONE'S NUMBER "
                                        "SEEMS TO NOT BE A POSITIVE INTEGER !")
                            else:
                                raise ValueError(f"{line_number}- THE NUMBER "
                                                 "OF DRONES MUST BE IN "
                                                 "THE FIRST LINE !")
                        elif key == 'start_hub' or key == 'end_hub':
                            if 'nb_drones' in keys_added:
                                if key not in keys_added:
                                    config[key] = self.zones_handling(
                                        value, line_number,
                                        key, reserved_names)
                                    keys_added.append(key)
                                else:
                                    raise ValueError(f"{line_number}- "
                                                     f"{key.upper()} IS "
                                                     "PRESENT TWICE !")
                            else:
                                raise ValueError(f"{line_number}- THE NUMBER "
                                                 "OF DRONES MUST BE IN "
                                                 "THE FIRST LINE !")
                        elif key == 'hub':
                            key = 'hub' + str(hubs)
                            hubs += 1
                            if 'nb_drones' in keys_added:
                                if key not in keys_added:
                                    config[key] = self.zones_handling(
                                        value, line_number,
                                        key, reserved_names)
                                    keys_added.append(key)
                                else:
                                    raise ValueError(f"{line_number}- "
                                                     f"{key.upper()} IS "
                                                     "PRESENT TWICE !")
                            else:
                                raise ValueError(f"{line_number}- THE NUMBER "
                                                 "OF DRONES MUST BE IN "
                                                 "THE FIRST LINE !")
                        elif key == 'connection':
                            missing_mandatory = [
                                k for k in ['nb_drones', 'start_hub',
                                            'end_hub'] if k not in keys_added
                                                ]
                            if missing_mandatory:
                                raise ValueError(
                                    f"{line_number}- missing mandatory "
                                    f"keys: {missing_mandatory}")
                            key = key + str(connections)
                            connections += 1

                            if 'nb_drones' not in keys_added:
                                raise ValueError(
                                    f"{line_number}- "
                                    "THE NUMBER OF DRONES MUST BE "
                                    "IN THE FIRST LINE !")

                            if key in keys_added:
                                raise ValueError(
                                    f"{line_number}- "
                                    f"{key.upper()} IS PRESENT TWICE !")
                            if '#' in value:
                                value = value.split('#', 1)[0].strip()
                            meta = None
                            if '[' in value and ']' in value:
                                try:
                                    main_part, meta_part = value.split('[', 1)
                                    meta_part = meta_part.split(']', 1)[0]
                                    value = main_part.strip()
                                    meta = meta_part.strip().lower()
                                except Exception:
                                    raise ValueError(
                                        f"{line_number}- "
                                        "INVALID METADATA FORMAT")
                            try:
                                one, two = value.split('-')
                            except Exception:
                                raise ValueError(
                                    f"{line_number}- "
                                    "THE CONNECTION FORMAT IS WRONG")
                            one = one.strip()
                            two = two.strip()
                            max_link_capacity = 1
                            if meta:
                                try:
                                    meta_one, meta_two = meta.split('=')
                                    meta_one = meta_one.strip()
                                    meta_two = meta_two.strip()
                                except Exception:
                                    raise ValueError(
                                        f"{line_number}- "
                                        "INVALID METADATA STRUCTURE")

                                if meta_one != 'max_link_capacity':
                                    raise ValueError(
                                        f"{line_number}- UNKNOWN METADATA KEY")
                                try:
                                    val = int(meta_two)
                                    if val <= 0:
                                        raise ValueError()
                                except Exception:
                                    raise ValueError(
                                        f"{line_number}- "
                                        "MAX_LINK_CAPACITY IS NOT A "
                                        "POSITIVE INTEGER")
                                max_link_capacity = val
                            if one not in reserved_names:
                                raise ValueError(
                                    f"{line_number}- UNKNOWN ZONE NAME "
                                    "(FIRST-HALF)")
                            if two not in reserved_names:
                                raise ValueError(
                                    f"{line_number}- UNKNOWN ZONE NAME "
                                    "(SECOND-HALF)")
                            if one == two:
                                raise ValueError(
                                    f"{line_number}- THE CONNECTION "
                                    "IS NOT BETWEEN TWO DIFFERENT ZONES")
                            if (one, two) in connections_dup:
                                raise ValueError(
                                    f"{line_number}- DUPLICATE "
                                    "CONNECTIONS PROVIDED")
                            elif (two, one) in connections_dup:
                                raise ValueError(
                                    f"{line_number}- DUPLICATE "
                                    "CONNECTIONS PROVIDED")
                            else:
                                connections_dup.append((one, two))
                            config[key] = {
                                "name1": one,
                                "name2": two,
                                "max_link": max_link_capacity
                            }

                            keys_added.append(key)
            has_connection = [k for k in keys_added
                              if k.startswith('connection')]
            if not has_connection:
                raise ValueError(
                    f"{line_number}- NO CONNECTION PROVIDED (MINIMUM 1)")
            for k in keys_added:
                if k == 'nb_drones' or 'connection' in k:
                    continue
                if not config[k].get('metadata'):
                    config[k]['metadata'] = {'zone': 'normal',
                                             'color': None, 'max_drones': 1}
                else:
                    k_keys = list(config[k].get('metadata').keys())
                    missing = [m for m in meta_keys if m not in k_keys]
                    for mi in missing:
                        if mi == 'zone':
                            config[k]['metadata'][mi] = 'normal'
                        elif mi == 'max_drones':
                            config[k]['metadata'][mi] = 1
                        elif mi == 'color':
                            config[k]['metadata'][mi] = None
            return config
