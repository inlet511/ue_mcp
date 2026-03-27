# Blueprint Tools

These endpoints handle Blueprint asset creation, component attachment, component property updates, static and skeletal mesh configuration, physics setup, compilation, and Pawn default property settings.

Common rules:

- Base path: `POST /tools/{toolName}`
- Request body: flat JSON object
- After Blueprint structure changes, usually call `compile_blueprint`

## `create_blueprint`

- Endpoint: `POST /tools/create_blueprint`
- Description: Creates a new Blueprint asset using the specified parent class.
- Body:
  - `name`: Required, Blueprint name
  - `parent_class`: Required, parent class name such as `Actor`, `Pawn`, or `Character`
- Returns: Creation result

## `add_component_to_blueprint`

- Endpoint: `POST /tools/add_component_to_blueprint`
- Description: Adds a component to an existing Blueprint and optionally applies transform and initial properties.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_type`: Required, component type using the class name without the `U` prefix
  - `component_name`: Required, new component name
  - `location`: Optional, component position `[x, y, z]`
  - `rotation`: Optional, component rotation `[pitch, yaw, roll]`
  - `scale`: Optional, component scale `[x, y, z]`
  - `component_properties`: Optional, extra component properties object
- Returns: Information about the added component

## `set_static_mesh_properties`

- Endpoint: `POST /tools/set_static_mesh_properties`
- Description: Assigns a static mesh asset to a StaticMeshComponent inside a Blueprint.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_name`: Required, StaticMeshComponent name
  - `static_mesh`: Optional, static mesh asset path, default `"/Engine/BasicShapes/Cube.Cube"`
- Returns: Success or failure result

## `set_component_property`

- Endpoint: `POST /tools/set_component_property`
- Description: Updates a single property on a specific Blueprint component.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_name`: Required, target component name
  - `property_name`: Required, property name to set
  - `property_value`: Required, property value
- Returns: Success or failure result

## `set_physics_properties`

- Endpoint: `POST /tools/set_physics_properties`
- Description: Applies common physics settings such as simulation, gravity, mass, and damping to a component.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_name`: Required, target component name
  - `simulate_physics`: Optional, default `true`
  - `gravity_enabled`: Optional, default `true`
  - `mass`: Optional, default `1.0`
  - `linear_damping`: Optional, default `0.01`
  - `angular_damping`: Optional, default `0.0`
- Returns: Success or failure result

## `set_skeletal_mesh_properties`

- Endpoint: `POST /tools/set_skeletal_mesh_properties`
- Description: Assigns a skeletal mesh and animation settings to a SkeletalMeshComponent.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `component_name`: Required, SkeletalMeshComponent name
  - `skeletal_mesh`: Required, skeletal mesh asset path
  - `animation_mode`: Optional, `Blueprint` or `Asset`, default `Blueprint`
  - `anim_class`: Optional, animation class path when `animation_mode` is `Blueprint`
- Returns: Success or failure result

## `compile_blueprint`

- Endpoint: `POST /tools/compile_blueprint`
- Description: Compiles the specified Blueprint so structural or property changes become valid in the editor.
- Body:
  - `blueprint_name`: Required, target Blueprint name
- Returns: Compilation result

## `set_blueprint_property`

- Endpoint: `POST /tools/set_blueprint_property`
- Description: Sets a property on the Blueprint class default object.
- Body:
  - `blueprint_name`: Required, target Blueprint name
  - `property_name`: Required, class default object property name
  - `property_value`: Required, property value
- Returns: Success or failure result

## `set_pawn_properties`

- Endpoint: `POST /tools/set_pawn_properties`
- Description: Applies a group of common Pawn or Character default settings in one request.
- Body:
  - `blueprint_name`: Required, target Pawn or Character Blueprint name
  - `auto_possess_player`: Optional, `Disabled`, `Player0`, `Player1`, and so on
  - `auto_possess_ai`: Optional, `Disabled`, `PlacedInWorld`, `Spawned`, or `PlacedInWorldOrSpawned`
  - `use_controller_rotation_yaw`: Optional, boolean
  - `use_controller_rotation_pitch`: Optional, boolean
  - `use_controller_rotation_roll`: Optional, boolean
  - `can_be_damaged`: Optional, boolean
- Returns: Response with per-property results
