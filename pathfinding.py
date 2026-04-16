import sys
from heapq import heappush as hpush, heappop as hpop
from parsingfile import Parsing
from pygame1 import Vedio


class Vertice():
    """Represents a zone (node) in the graph."""

    def __init__(self, zone: dict) -> None:
        """Initialize a zone vertex.

        Args:
            zone (dict): Zone data containing name, coordinates, and metadata.
        """
        self.name = zone['name']
        self.x = zone['x']
        self.y = zone['y']
        self.metadata = zone['metadata']
        self.neighbors: list[Vertice] = []
        self.cost: int | float = 0
        if self.metadata['zone'] == 'normal':
            self.cost = 1
        elif self.metadata['zone'] == 'priority':
            self.cost = 0.9
        elif self.metadata['zone'] == 'restricted':
            self.cost = 2
        elif self.metadata['zone'] == 'blocked':
            self.cost = float('inf')


class Edge():
    """Represents a connection between two zones."""

    def __init__(self, connection: dict) -> None:
        """Initialize a connection edge.

        Args:
            connection (dict): Connection data between two zones.
        """
        self.name1 = connection['name1']
        self.name2 = connection['name2']
        self.max_link = connection['max_link']
        self.occurence: int | float = 0


class Drone():
    """Represents a drone moving along a computed path."""

    def __init__(self, path: list, id: int) -> None:
        """Initialize a drone with a path and ID.

        Args:
            path (list): List of zone names forming the route.
            id (int): Drone identifier.
        """
        self.path: list[str] = path
        self.id = id
        self.steps = 0
        self.delivered = False
        self.wait_turns = 0
        self.in_transit = False
        self.transit_target: None | str = None
        self.transit_connection = None
        self.just_arrived = False

    def current_zone(self) -> str:
        """Get current zone of the drone.

        Returns:
            str: Current zone name.
        """
        return self.path[self.steps]

    def next_zone(self) -> str:
        """Get next zone in path.

        Returns:
            str: Next zone or empty string if none.
        """
        if self.steps + 1 < len(self.path):
            return self.path[self.steps + 1]
        return ""


class Graph():
    """Graph structure handling zones, connections, and routing."""

    def __init__(self, config: dict) -> None:
        """Initialize graph from configuration.

        Args:
            config (dict): Parsed configuration dictionary.
        """
        self.config = config
        self.number_drones = config['nb_drones']
        self.zones: dict[str, Vertice] = {}
        self.connections: dict[str, Edge] = {}
        self.start = Vertice(self.config['start_hub'])
        self.end = Vertice(self.config['end_hub'])

    def setup_zones(self) -> None:
        """Create zones (vertices) from configuration."""
        start = self.start
        end = self.end
        self.zones[start.name] = start
        self.zones[end.name] = end
        self.start = start
        self.end = end

        for c in self.config:
            if c.startswith('hub'):
                v = Vertice(self.config[c])
                self.zones[v.name] = v

    def setup_connections(self) -> None:
        """Create connections (edges) between zones."""
        for c in self.config:
            if c.startswith('connection'):
                edge = Edge(self.config[c])
                self.connections[c] = edge
                zone_a = self.zones[edge.name1]
                zone_b = self.zones[edge.name2]
                zone_a.neighbors.append(zone_b)
                zone_b.neighbors.append(zone_a)

    def get_connection(self, name1: str, name2: str) -> Edge | None:
        """Get connection between two zones.

        Args:
            name1 (str): First zone.
            name2 (str): Second zone.

        Returns:
            Edge | None: Connection object if exists.
        """
        for conn in self.connections.values():
            if (conn.name1 == name1 and conn.name2 == name2) or \
               (conn.name1 == name2 and conn.name2 == name1):
                return conn
        return None

    def find_shortest_path(self) -> list:
        """Find shortest path using Dijkstra algorithm.

        Returns:
            list: Path of zone names.
        """
        zones_cost = {zone: float('inf') for zone in self.zones}
        zones_cost[self.start.name] = 0
        parents = {self.start.name: None}
        heap: list[tuple] = [(0, self.start.name)]

        while heap:
            current_cost, current = hpop(heap)
            if current == self.end.name:
                break
            if current_cost > zones_cost[current]:
                continue

            for neighbor_vertice in self.zones[current].neighbors:
                connection = self.get_connection(
                    current, neighbor_vertice.name)
                assert connection is not None
                new_cost = current_cost + neighbor_vertice.cost \
                    + connection.occurence
                if new_cost < zones_cost[neighbor_vertice.name]:
                    zones_cost[neighbor_vertice.name] = new_cost
                    parents[neighbor_vertice.name] = current
                    hpush(heap, (new_cost, neighbor_vertice.name))

        if self.end.name not in parents:
            return []

        path = []
        node = self.end.name
        while node is not None:
            path.append(node)
            node = parents.get(node)
        path.reverse()
        return path

    def find_all_paths(self) -> list[list]:
        """Find multiple possible paths.

        Returns:
            list[list]: List of paths.

        Raises:
            ValueError: If no path exists.
        """
        paths: list[list] = []
        while True:
            path = self.find_shortest_path()
            if not path:
                break
            if path in paths:
                break
            paths.append(path)
            for i in range(len(path) - 1):
                conn = self.get_connection(path[i], path[i + 1])
                assert conn is not None
                if conn and self.number_drones < 25:
                    conn.occurence += 2
                else:
                    conn.occurence += 0.5

        for conn in self.connections.values():
            conn.occurence = 0

        if not paths:
            raise ValueError("NO PATH FOUND - DISCONNECTED MAP")

        return paths

    def assign_drones(self, paths: list[list]) -> dict[int, list]:
        """Assign drones to paths.

        Args:
            paths (list[list]): Available paths.

        Returns:
            dict[int, list]: Drone assignments.
        """
        assignments: dict[int, list] = {}
        for i in range(self.number_drones):
            drone_id = i + 1
            path = paths[i % len(paths)]
            assignments[drone_id] = path
        return assignments

    @staticmethod
    def print_color(text: str, color_name: str) -> str:
        """Return colored text.

        Args:
            text (str): Text to color.
            color_name (str): Color name.

        Returns:
            str: Colored string.
        """
        colors = {
            'red': 196,
            'blue': 21,
            'white': 15,
            'yellow': 226,
            'green': 2,
            'orange': 208,
            'black': 0,
            'brown': 94,
            'purple': 129,
            'cyan': 51,
            'gray': 244
        }
        return (f"\033[38;5;{colors.get(color_name, 15)}m{text}\033[0m")

    def simulation_mandatory(self, assignments: dict[int, list]) -> None:
        """Run full simulation with formatted output.

           Args:
                assignments (dict): each drone with it's path
        """
        drones = [Drone(path, id) for id, path in assignments.items()]
        drone_ids = sorted(d.id for d in drones)
        col_width = 20
        turn = 1

        while not all(d.delivered for d in drones):
            turn_moves = {}
            zone_fillness: dict[str, int] = {}
            link_fillness: dict[tuple, int] = {}

            for drone in drones:
                if drone.just_arrived:
                    drone.just_arrived = False

            for drone in drones:
                if drone.delivered or not drone.in_transit:
                    continue
                next = drone.transit_target
                if next is None:
                    continue
                current = drone.current_zone()
                drone.in_transit = False
                drone.just_arrived = True
                drone.steps += 1
                drone.wait_turns = 0
                if next == self.end.name:
                    drone.delivered = True
                text = f'D{drone.id}-{next}'
                text = f"{text:<{col_width}}"
                turn_moves[drone.id] = self.print_color(
                    text, self.zones[next].metadata.get('color', 'white'))

            for drone in drones:
                if drone.in_transit or drone.delivered or drone.just_arrived:
                    continue
                next = drone.next_zone()
                if not next:
                    continue
                next_max_drones = self.zones[next].metadata['max_drones']
                current = drone.current_zone()
                conn = self.get_connection(current, next)
                assert conn is not None
                conn_max_link = conn.max_link if conn.max_link else 1
                conn_link = tuple(sorted([current, next]))
                next_zone_type = self.zones[next].metadata['zone']

                if next_zone_type != 'restricted':
                    if zone_fillness.get(next, 0) < next_max_drones \
                            and link_fillness.get(
                                conn_link, 0) < conn_max_link:
                        drone.steps += 1
                        zone_fillness[next] = zone_fillness.get(next, 0) + 1
                        link_fillness[conn_link] = link_fillness.get(
                            conn_link, 0) + 1
                        text = f"D{drone.id}-{next}"
                        text = f"{text:<{col_width}}"
                        turn_moves[drone.id] = self.print_color(
                            text, self.zones[next].metadata.get(
                                'color', 'white'))
                        if next == self.end.name:
                            drone.delivered = True
                    else:
                        drone.wait_turns += 1
                        continue
                else:
                    if link_fillness.get(conn_link, 0) < conn_max_link:
                        link_fillness[conn_link] = link_fillness.get(
                            conn_link, 0) + 1
                        zone_fillness[next] = zone_fillness.get(next, 0) + 1
                        drone.in_transit = True
                        drone.transit_target = next
                        drone.wait_turns = 0
                        text = f"D{drone.id}-{current}-{next}"
                        text = f"{text:<{col_width}}"
                        turn_moves[drone.id] = text
                    else:
                        drone.wait_turns += 1
                        continue

            line = "".join(
                turn_moves.get(id, " " * col_width) for id in drone_ids)
            print(f"{f'TURN{turn}->':<10}{line}")
            turn += 1

        print(f"TOTAL TURNS : {turn - 1}")

    def simulation_customized(self, assignments: dict[int, list]) -> None:
        """Run simplified simulation with step-by-step output.

           Args:
                assignments (dict): each drone with it's path
        """
        drones = [Drone(path, id) for id, path in assignments.items()]
        turn = 1

        while not all(d.delivered for d in drones):
            turn_moves = []
            zone_fillness: dict[str, int] = {}
            link_fillness: dict[tuple, int] = {}

            for drone in drones:
                if drone.just_arrived:
                    drone.just_arrived = False

            for drone in drones:
                if drone.delivered or not drone.in_transit:
                    continue
                next = drone.transit_target
                if next is None:
                    continue
                current = drone.current_zone()
                drone.in_transit = False
                drone.just_arrived = True
                drone.steps += 1
                drone.wait_turns = 0
                if next == self.end.name:
                    drone.delivered = True
                text = f'D{drone.id}-{next}'
                turn_moves.append(text)

            for drone in drones:
                if drone.in_transit or drone.delivered or drone.just_arrived:
                    continue
                next = drone.next_zone()
                if not next:
                    continue

                next_max_drones = self.zones[next].metadata['max_drones']
                current = drone.current_zone()
                conn = self.get_connection(current, next)
                assert conn is not None
                conn_max_link = conn.max_link if conn.max_link else 1
                conn_link = tuple(sorted([current, next]))
                next_zone_type = self.zones[next].metadata['zone']

                if next_zone_type != 'restricted':
                    if zone_fillness.get(next, 0) < next_max_drones \
                            and link_fillness.get(
                                conn_link, 0) < conn_max_link:
                        drone.steps += 1
                        zone_fillness[next] = zone_fillness.get(next, 0) + 1
                        link_fillness[conn_link] = link_fillness.get(
                            conn_link, 0) + 1
                        text = f"D{drone.id}-{next}"
                        turn_moves.append(text)
                        if next == self.end.name:
                            drone.delivered = True
                    else:
                        turn_moves.append(f"D{drone.id}-WAIT")
                        drone.wait_turns += 1
                        continue
                else:
                    if link_fillness.get(conn_link, 0) < conn_max_link:
                        link_fillness[conn_link] = link_fillness.get(
                            conn_link, 0) + 1
                        zone_fillness[next] = zone_fillness.get(next, 0) + 1
                        drone.in_transit = True
                        drone.transit_target = next
                        drone.wait_turns = 0
                        text = f"D{drone.id}-{current}-{next}"
                        turn_moves.append(text)
                    else:
                        turn_moves.append(f'D{drone.id}-WAIT')
                        drone.wait_turns += 1
                        continue

            print(f'TURN{turn}:')
            for move in sorted(turn_moves,
                               key=lambda x: int(x.split('-')[0][1:])):
                print(move)
            print()
            turn += 1

        print(f"TOTAL TURNS : {turn - 1}")


try:
    if sys.prefix != sys.base_prefix:
        if len(sys.argv) < 2:
            raise ValueError("TRY: 'make run' ! FOR DEFAULT MAP.TXT TESTING")
        if len(sys.argv) == 2 and sys.argv[1] != 'map.txt':
            raise ValueError("THE MAP NAME MUST BE 'map.txt' !")
        file = Parsing()
        config = file.parsing(sys.argv[1])
        config['end_hub']['metadata']['max_drones'] = float('inf')
        if config['end_hub']['metadata']['zone'] == 'blocked':
            raise ValueError("THE DESTINATION ZONE IS BLOCKED")
        config['start_hub']['metadata']['max_drones'] = float('inf')
        config['start_hub']['metadata']['zone'] = 'normal'
        graph = Graph(config)
        graph.setup_zones()
        graph.setup_connections()
        paths = graph.find_all_paths()
        for path in paths:
            print(path)
        assigned_paths = graph.assign_drones(paths)
        if graph.number_drones > 10:
            try:
                choice = input(
                    'ENTER 1 FOR THE MANDATORY SIMULATION AND '
                    '2 FOR A CUSTOMIZED'
                    ' SIMULATION: ')
            except KeyboardInterrupt:
                raise ValueError('YOU INTERRUPTED THE KEYBOARD !')
            if choice == '1':
                graph.simulation_mandatory(assigned_paths)
            elif choice == '2':
                graph.simulation_customized(assigned_paths)
            else:
                raise ValueError('INVALID CHOICE')
        else:
            graph.simulation_mandatory(assigned_paths)
            try:
                simulation_choice = input(
                    "IF THIS IS A MAP FROM THE SUBJECT AND IT'S IN THE "
                    "EASY - MEDIUM , ENTER IT'S NAME FOR VISUALIZATION: ")
            except KeyboardInterrupt:
                raise ValueError("\nYOU INTERRUPTED THE KEYBOARD")
        vedio = Vedio(simulation_choice)
        vedio.play_visualization()
    else:
        raise ValueError("MUST RUN THE SCRIPT IN A "
                         "VIRTUAL ENVIRONMENT FOR DEPENDENCIES ISOLATION!\n"
                         "1 - 'make install' FOR INSTALLING THE NECESSARY "
                         "DEPENDENCIES AND SETTING UP THE VIRTUAL ENVIRONMENT"
                         "\n2 - 'poetry env activate' copy the output and "
                         "type it in the command line\n3 - 'make run'")
except Exception as e:
    print(e)
