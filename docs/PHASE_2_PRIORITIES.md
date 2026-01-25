# Phase 2: Core UI Components - Implementation Priorities

## Overview

Phase 2 builds the foundational UI containers and core components. This phase has **critical path dependencies**: three container components must be built first before other work can proceed in parallel.

## Critical Path: Foundation Containers

### Start With These Three (Sequential)

These components are **blocking dependencies** for all panels and most other components. They must be built **in order** before parallelization is possible:

#### 1. ActivityBar (Week 1)
**Why critical**: All panels depend on ActivityBar for navigation. No panel can be properly integrated without it.

**Path**: `app/components/activity_bar.py`

**Tasks**:
- Create ActivityBar component
- Implement ActivityBarItem model
- Add icon button rendering
- Add tooltip support
- Implement badge notifications
- Add selection state
- Implement item reordering
- Add context menu support

**Dependencies**: IconSystem (can build in parallel)

**Blocks**: All panels (Explorer, Search, Source Control, etc.)

---

#### 2. Sidebar (Week 2)
**Why critical**: Provides the container where panels actually render. Without it, panels have nowhere to live.

**Path**: `app/components/sidebar.py`

**Tasks**:
- Create Sidebar component
- Implement panel registration
- Add panel switching
- Implement resize handle
- Add width persistence
- Implement collapse/expand animation
- Add secondary sidebar support
- Create BasePanel class

**Dependencies**: ActivityBar, StateManager (for width persistence)

**Blocks**: All sidebar panels (Explorer, Search, Source Control, Extensions)

---

#### 3. BottomPanel (Week 3)
**Why critical**: Required for Terminal, Output, Problems, and Debug Console. These are frequently-used features.

**Path**: `app/components/bottom_panel.py`

**Tasks**:
- Create BottomPanel component
- Implement tab bar
- Add tab switching
- Implement resize handle
- Add maximize/restore
- Implement badge counts
- Add height persistence
- Create default tabs (Terminal, Output, Problems)

**Dependencies**: StateManager (for height persistence), Tab system

**Blocks**: Terminal, Output, Problems, Debug Console panels

---

## Parallelization Opportunities

Once the foundation containers are complete, the following components can be built **in parallel** across multiple agents or work sessions:

### Core Component Group (~12 components, 2-3 weeks)

These are essential, frequently-used components with minimal interdependencies:

#### Input Components (can parallelize)
- **Button** (`app/components/button.py`) - No dependencies
- **IconButton** (`app/components/icon_button.py`) - Depends on Icon
- **Input** (`app/components/input.py`) - No dependencies
- **Select** (`app/components/select.py`) - No dependencies
- **Checkbox** (`app/components/checkbox.py`) - No dependencies
- **Switch** (`app/components/switch.py`) - No dependencies

#### Display Components (can parallelize)
- **Badge** (`app/components/badge.py`) - No dependencies
- **Tag** (`app/components/tag.py`) - No dependencies
- **Icon** (`app/components/icon.py`) - No dependencies (but blocks IconButton)
- **Tooltip** (`app/components/tooltip.py`) - No dependencies

#### Layout Components (can parallelize)
- **Card** (`app/components/card.py`) - No dependencies
- **Divider** (`app/components/divider.py`) - No dependencies

### Secondary Component Group (~20 components, 3-4 weeks)

These components can be built after core components exist, but still in parallel:

- TextArea, RadioGroup, Slider, NumberInput
- Tabs, Collapsible, Accordion, Splitter, ScrollArea
- Tree, ListView, Table, Avatar
- Alert, LoadingOverlay, EmptyState, Popover
- SearchInput, FilterBar, ActionBar, Form

---

## Dependency Graph (Visual)

```
Foundation (Sequential):
┌─────────────┐
│ ActivityBar │ ← Week 1
└──────┬──────┘
       │
       ▼
   ┌─────────┐
   │ Sidebar │ ← Week 2
   └────┬────┘
        │
        ▼
 ┌─────────────┐
 │ BottomPanel │ ← Week 3
 └──────┬──────┘
        │
        ▼
  Parallelization Enabled ✓


Core Components (Parallel after Week 3):
┌─────────┬─────────┬──────────┬──────────┬──────────┐
│ Button  │ Input   │ Select   │ Checkbox │ Switch   │
├─────────┼─────────┼──────────┼──────────┼──────────┤
│ Badge   │ Tag     │ Icon     │ Tooltip  │ Card     │
├─────────┼─────────┼──────────┼──────────┼──────────┤
│ Divider │ Alert   │ Loading  │ Empty    │ Popover  │
└─────────┴─────────┴──────────┴──────────┴──────────┘
```

---

## Multi-Agent Collaboration

Once foundation containers are complete, Phase 2 supports **efficient parallel development**:

### Agent Assignment Pattern

- **Agent 1 (Foundation)**: ActivityBar → Sidebar → BottomPanel (sequential, weeks 1-3)
- **Agent 2 (Input)**: Button, Input, Select, Checkbox, Switch, RadioGroup, TextArea, Slider
- **Agent 3 (Display)**: Icon, Badge, Tag, Avatar, Tooltip, EmptyState
- **Agent 4 (Layout)**: Card, Tabs, Collapsible, Accordion, Splitter, ScrollArea, Divider
- **Agent 5 (Data)**: Tree, ListView, Table
- **Agent 6 (Composite)**: SearchInput, FilterBar, ActionBar, Form, CommandPalette
- **Agent 7 (Panels)**: ExplorerPanel, SearchPanel, SourceControlPanel (after week 3)
- **Agent 8 (Panels)**: TerminalPanel, OutputPanel, ProblemsPanel (after week 3)

---

## Phase 2 Completion Criteria

- [ ] ActivityBar rendering and navigation working
- [ ] Sidebar with panel registration and switching working
- [ ] BottomPanel with tab switching working
- [ ] At least 12 core components implemented
- [ ] At least 3 panels implemented (e.g., Explorer, Terminal, Output)
- [ ] MainWindow integrating all three containers
- [ ] Theme system applied to all components
- [ ] Basic keyboard shortcuts working
- [ ] State persistence for window size, sidebar width, bottom panel height

---

## Next Steps After Phase 2

With Phase 2 complete, the project can proceed to:
- **Phase 3**: Add remaining input components (advanced inputs, validation)
- **Phase 4**: Build data display components (advanced trees, tables, virtual scrolling)
- **Phase 7**: Implement all panels (Explorer, Search, Source Control, Terminal, etc.)
- **Phase 8**: Add editor area and advanced UI (tabs, breadcrumbs, split views)

The foundation containers from Phase 2 make all subsequent phases significantly easier.
