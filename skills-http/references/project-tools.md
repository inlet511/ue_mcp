# Project Tools

These endpoints handle project-level input mapping configuration.

Common rules:

- Base path: `POST /tools/{toolName}`
- Request body: flat JSON object

## `create_input_mapping`

- Endpoint: `POST /tools/create_input_mapping`
- Description: Creates a project-level input mapping entry for an action or axis.
- Body:
  - `action_name`: Required, input action name
  - `key`: Required, key name such as `SpaceBar` or `LeftMouseButton`
  - `input_type`: Optional, `Action` or `Axis`, default `Action`
- Returns: Success or failure result
