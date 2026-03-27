# Editor Tools

These endpoints handle actor queries, spawning, deletion, transforms, viewport focus, Blueprint actor spawning, and asset import in the current level.

Common rules:

- Base path: `POST /tools/{toolName}`
- Request body: flat JSON object
- `toolName` is the exact name shown in each section below
- Use JSON arrays for `location`, `rotation`, and `scale`

## `get_actors_in_level`

- Endpoint: `POST /tools/get_actors_in_level`
- Description: Returns actors from the current level and can narrow the result set by actor name or actor class.
- Body:
  - `name_pattern`: Optional, case-insensitive actor name substring filter
  - `actor_class`: Optional, case-insensitive actor class substring filter
- Returns: Array of actor dictionaries
- Constraint: if the user has not specified filtering, clarify whether they want name filtering or class filtering before calling this tool

## `find_actors_by_name`

- Endpoint: `POST /tools/find_actors_by_name`
- Description: Searches the current level for actors whose names match the provided pattern.
- Body:
  - `pattern`: Required, name match pattern
- Returns: Array of actor names

## `spawn_actor`

- Endpoint: `POST /tools/spawn_actor`
- Description: Spawns a new actor of the requested type into the current level at the given transform.
- Body:
  - `name`: Required, new actor name, must be unique
  - `actor_type`: Required, actor type such as `StaticMeshActor` or `PointLight`
  - `location`: Optional, `[x, y, z]`, default `[0.0, 0.0, 0.0]`
  - `rotation`: Optional, `[pitch, yaw, roll]`, default `[0.0, 0.0, 0.0]`
- Returns: Properties of the created actor

## `delete_actor`

- Endpoint: `POST /tools/delete_actor`
- Description: Removes the specified actor from the current level.
- Body:
  - `name`: Required, target actor name
- Returns: Unreal operation result

## `set_actor_transform`

- Endpoint: `POST /tools/set_actor_transform`
- Description: Updates one or more transform fields on an actor, including location, rotation, and scale.
- Body:
  - `name`: Required, target actor name
  - `location`: Optional, `[x, y, z]`
  - `rotation`: Optional, `[pitch, yaw, roll]`
  - `scale`: Optional, `[x, y, z]`
- Returns: Unreal operation result

## `get_actor_properties`

- Endpoint: `POST /tools/get_actor_properties`
- Description: Reads the current property values for the specified actor.
- Body:
  - `name`: Required, target actor name
- Returns: Actor properties dictionary

## `set_actor_property`

- Endpoint: `POST /tools/set_actor_property`
- Description: Sets a single named property on an actor to a new value.
- Body:
  - `name`: Required, actor name
  - `property_name`: Required, property name to update
  - `property_value`: Required, value to assign
- Returns: Response dictionary with operation status

## `focus_viewport`

- Endpoint: `POST /tools/focus_viewport`
- Description: Moves the editor viewport camera to focus either on a target actor or on a world-space location.
- Body:
  - `target`: Optional, actor name to focus; if provided, `location` is ignored
  - `location`: Optional, focus location `[x, y, z]`
  - `distance`: Optional, viewport distance, default `1000.0`
  - `orientation`: Optional, viewport orientation `[pitch, yaw, roll]`
- Returns: Unreal operation result

## `spawn_blueprint_actor`

- Endpoint: `POST /tools/spawn_blueprint_actor`
- Description: Creates a level instance from an existing Blueprint asset.
- Body:
  - `blueprint_name`: Required, Blueprint name to instantiate
  - `actor_name`: Required, name of the spawned actor
  - `location`: Optional, `[x, y, z]`, default `[0.0, 0.0, 0.0]`
  - `rotation`: Optional, `[pitch, yaw, roll]`, default `[0.0, 0.0, 0.0]`
- Returns: Properties of the spawned actor

## `import_asset`

- Endpoint: `POST /tools/import_asset`
- Description: Imports an external 3D asset file into the Unreal Content Browser.
- Body:
  - `file_path`: Required, full local file path, for example `C:/Models/Enemy.fbx`
  - `destination_path`: Required, Unreal Content Browser destination path, for example `/Game/Characters/Enemies`
  - `import_type`: Optional, `auto`, `StaticMesh`, or `SkeletalMesh`, default `auto`
- Returns: Import result, asset path, and related metadata
