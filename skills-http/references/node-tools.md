# Node Tools

These endpoints handle Blueprint Event Graph editing, including event nodes, input nodes, function call nodes, variables, component references, self references, node lookup, and node connections.

Common rules:

- Base path: `POST /tools/{toolName}`
- Request body: flat JSON object
- Node positions are usually `[x, y]`
- Save returned `node_id` values before connecting nodes

## `add_blueprint_event_node`

- Endpoint: `POST /tools/add_blueprint_event_node`
- Description: Adds an event entry node to the Blueprint Event Graph.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `event_name`: Required, event name; standard events use the `Receive` prefix, for example `ReceiveBeginPlay` or `ReceiveTick`
  - `node_position`: Optional, node position `[x, y]`
- Returns: Response with `node_id` and operation status

## `add_blueprint_input_action_node`

- Endpoint: `POST /tools/add_blueprint_input_action_node`
- Description: Adds an input action event node that reacts to a configured input mapping.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `action_name`: Required, input action name to respond to
  - `node_position`: Optional, node position `[x, y]`
- Returns: Response with `node_id` and operation status

## `add_blueprint_function_node`

- Endpoint: `POST /tools/add_blueprint_function_node`
- Description: Adds a function call node to the Event Graph and optionally fills in node parameters.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `target`: Required, function call target such as a component name or `self`
  - `function_name`: Required, function name to call
  - `params`: Optional, function node parameters object
  - `node_position`: Optional, node position `[x, y]`
- Returns: Response with `node_id` and operation status

## `connect_blueprint_nodes`

- Endpoint: `POST /tools/connect_blueprint_nodes`
- Description: Connects one node pin to another node pin in the Blueprint graph.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `source_node_id`: Required, source node ID
  - `source_pin`: Required, source node output pin name
  - `target_node_id`: Required, target node ID
  - `target_pin`: Required, target node input pin name
- Returns: Connection result

## `add_blueprint_variable`

- Endpoint: `POST /tools/add_blueprint_variable`
- Description: Declares a new Blueprint variable and can optionally expose it to the editor.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `variable_name`: Required, variable name
  - `variable_type`: Required, variable type such as `Boolean`, `Integer`, `Float`, or `Vector`
  - `is_exposed`: Optional, whether to expose the variable to the editor, default `false`
- Returns: Creation result

## `add_blueprint_get_self_component_reference`

- Endpoint: `POST /tools/add_blueprint_get_self_component_reference`
- Description: Adds a node that references one of the Blueprint's own components.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_name`: Required, component name to reference
  - `node_position`: Optional, node position `[x, y]`
- Returns: Response with `node_id` and operation status

## `add_blueprint_self_reference`

- Endpoint: `POST /tools/add_blueprint_self_reference`
- Description: Adds a `Get Self` node to the Blueprint graph.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `node_position`: Optional, node position `[x, y]`
- Returns: Response with `node_id` and operation status

## `find_blueprint_nodes`

- Endpoint: `POST /tools/find_blueprint_nodes`
- Description: Searches the Blueprint graph for nodes that match the requested type or event category.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `node_type`: Optional, node type to find such as `Event`, `Function`, or `Variable`
  - `event_type`: Optional, specific event type to find such as `BeginPlay` or `Tick`
- Returns: Response with an array of node IDs and operation status
