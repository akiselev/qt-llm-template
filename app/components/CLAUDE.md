# CLAUDE.md

UI components for qt-llm-template.

## Index

| File               | Contents (WHAT)                                      | Read When (WHEN)                                   |
| ------------------ | ---------------------------------------------------- | -------------------------------------------------- |
| `icon.py`          | Icon widget using Font Awesome Unicode               | Rendering icons, creating icon pixmaps            |
| `activity_bar.py`  | ActivityBar navigation, item management, badges      | Building sidebar navigation, adding activity items |
| `sidebar.py`       | Sidebar with panel management, state persistence     | Adding sidebar panels, managing panel switching    |
| `bottom_panel.py`  | Bottom panel with tabs, badge support                | Adding bottom tabs, managing tab content           |
| `button.py`        | Button with 4 variants, 3 sizes, loading state       | Adding action buttons, building forms              |
| `icon_button.py`   | Icon-only button using QToolButton                   | Adding toolbar buttons, creating icon actions      |
| `input.py`         | Text input with icons, error state, clear button     | Building forms, validating user input              |
| `select.py`        | Dropdown with search, SelectOption dataclass         | Creating selectable lists, building filters        |
| `checkbox.py`      | Checkbox with label, description, indeterminate      | Creating toggleable options, multi-select          |
| `switch.py`        | Toggle switch with animated on/off state             | Building settings panels, enabling features        |
| `badge.py`         | Badge with 5 variants, 2 sizes                       | Displaying counts, status indicators               |
| `tag.py`           | Tag with icon, removable option, click/remove signals| Building tag lists, filtering UI                   |
| `tooltip.py`       | Static helper for installing tooltips with delay     | Adding contextual help to widgets                  |
| `card.py`          | Container with header/content/footer, collapsible    | Grouping related content, creating sections        |
| `divider.py`       | Horizontal/vertical divider with optional text       | Separating UI sections, creating visual breaks     |
| `README.md`        | Component architecture, data flow, design invariants | Understanding component system design              |
