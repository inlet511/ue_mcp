# UMG Tools

These endpoints handle Widget Blueprint creation, text and button insertion, widget event binding, viewport display, and text binding setup.

Common rules:

- Base path: `POST /tools/{toolName}`
- Request body: flat JSON object
- Use `[x, y]` arrays for positions and sizes
- Use `[r, g, b, a]` arrays for colors with values from `0.0` to `1.0`

## `create_umg_widget_blueprint`

- Endpoint: `POST /tools/create_umg_widget_blueprint`
- Description: Creates a new Widget Blueprint asset under the specified content path.
- Body:
  - `widget_name`: Required, Widget Blueprint name
  - `parent_class`: Optional, parent class, default `UserWidget`
  - `path`: Optional, creation path, default `/Game/UI`
- Returns: Response with success status and widget path

## `add_text_block_to_widget`

- Endpoint: `POST /tools/add_text_block_to_widget`
- Description: Inserts a Text Block widget into the target Widget Blueprint and applies initial layout and style values.
- Body:
  - `widget_name`: Required, target Widget Blueprint name
  - `text_block_name`: Required, new Text Block name
  - `text`: Optional, initial text
  - `position`: Optional, `[x, y]`, default `[0.0, 0.0]`
  - `size`: Optional, `[width, height]`, default `[200.0, 50.0]`
  - `font_size`: Optional, default `12`
  - `color`: Optional, `[r, g, b, a]`, default white
- Returns: Response with operation status and component properties

## `add_button_to_widget`

- Endpoint: `POST /tools/add_button_to_widget`
- Description: Inserts a Button widget into the target Widget Blueprint and applies initial text, layout, and color values.
- Body:
  - `widget_name`: Required, target Widget Blueprint name
  - `button_name`: Required, new Button name
  - `text`: Optional, button text
  - `position`: Optional, `[x, y]`, default `[0.0, 0.0]`
  - `size`: Optional, `[width, height]`, default `[200.0, 50.0]`
  - `font_size`: Optional, default `12`
  - `color`: Optional, button text color
  - `background_color`: Optional, button background color
- Returns: Response with operation status and button properties

## `bind_widget_event`

- Endpoint: `POST /tools/bind_widget_event`
- Description: Binds a widget event such as `OnClicked` to a generated or named handler function.
- Body:
  - `widget_name`: Required, target Widget Blueprint name
  - `widget_component_name`: Required, widget component name such as a button name
  - `event_name`: Required, event name such as `OnClicked`
  - `function_name`: Optional, function name to bind; if omitted, the default naming is used
- Returns: Response with operation status and binding details

## `add_widget_to_viewport`

- Endpoint: `POST /tools/add_widget_to_viewport`
- Description: Creates a runtime instance of the Widget Blueprint and adds it to the viewport.
- Body:
  - `widget_name`: Required, Widget Blueprint name to display
  - `z_order`: Optional, default `0`
- Returns: Response with operation status and widget instance information

## `set_text_block_binding`

- Endpoint: `POST /tools/set_text_block_binding`
- Description: Creates a property binding for a Text Block widget, usually for text or visibility updates.
- Body:
  - `widget_name`: Required, target Widget Blueprint name
  - `text_block_name`: Required, Text Block name to bind
  - `binding_property`: Required, property name to bind to
  - `binding_type`: Optional, default `Text`, can also be `Visibility` and others
- Returns: Response with operation status and binding details
