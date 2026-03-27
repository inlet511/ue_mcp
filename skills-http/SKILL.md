---
name: ue
description: "Unreal Engine 5 automation over HTTP. Supports Editor operations, Blueprint creation and manipulation, Blueprint graph node editing, UMG widgets, and project settings. Use this skill whenever the user wants to control Unreal Engine by sending HTTP POST requests to /tools/{toolName}."
---

# Unreal Engine Skill

This skill controls Unreal Engine 5 through the local HTTP bridge.
Use `POST /tools/{toolName}` for all Unreal actions.

## Workflow

1. Read only the reference file needed for the current task.
2. Send a `POST` request to `http://127.0.0.1:8000/tools/{toolName}`.
3. Pass parameters as a flat JSON object in the request body.
4. Treat the call as failed if the response returns `status: "error"` or `success: false`.

## HTTP Rules

- Base URL: `http://127.0.0.1:8000`
- `toolName` must exactly match the tool name documented in the references, for example `spawn_actor` or `create_blueprint`
- Request bodies use flat JSON objects
- Use JSON arrays for vectors, rotations, scales, colors, and graph positions
- Before calling `get_actors_in_level`, clarify whether the user wants filtering by name or by class if they have not specified it

## HTTP Examples

List all actors in the current level:

```bash
curl -X POST http://127.0.0.1:8000/tools/get_actors_in_level \
  -H "Content-Type: application/json" \
  -d '{}'
```

Create a new actor:

```bash
curl -X POST http://127.0.0.1:8000/tools/spawn_actor \
  -H "Content-Type: application/json" \
  -d '{"name":"SM_Test","actor_type":"StaticMeshActor","location":[0,0,100],"rotation":[0,0,0]}'
```

## Reference Index

- [Editor Tools](references/editor-tools.md)
  Actor queries, spawning, deletion, transforms, viewport focus, Blueprint actor spawning, and asset import
- [Blueprint Tools](references/blueprint-tools.md)
  Blueprint creation, component attachment, component properties, mesh and physics setup, compilation, and Pawn defaults
- [Node Tools](references/node-tools.md)
  Blueprint Event Graph node creation, variable creation, node lookup, and node wiring
- [UMG Tools](references/umg-tools.md)
  Widget Blueprint creation, text and button insertion, event binding, viewport display, and text binding
- [Project Tools](references/project-tools.md)
  Project-level input mapping configuration

## Usage Guidance

### UMG

- Use readable, stable widget names
- Design layouts with resolution changes in mind
- Prefer bindings for dynamic text
- Use meaningful event function names

### Editor / Actor

- Keep actor names unique where possible
- Confirm the target exists before editing it
- Clean up temporary actors
- Clarify filters before large batch operations

### Blueprint

- Call `compile_blueprint` after Blueprint structure changes
- Keep variable, function, and component naming consistent
- Keep node layouts organized for maintainability

### Error Handling

- Check every JSON response
- Clarify uncertain parameters before calling tools
- In multi-step changes, stop on failure instead of stacking more operations on top
