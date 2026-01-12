# Clarifying Questions

Please answer these questions inline to help refine the template design.

---

## Scope & Goals

### Q1: What's the primary use case for this template?

Is this template for:
- [ ] General-purpose desktop apps
- [ ] Document/content viewers
- [ ] Developer tools (IDEs, debuggers)
- [ ] Data analysis tools
- [ ] All of the above

**Your answer:**


### Q2: What's the target skill level of users?

Who will use this template:
- [ ] LLM agents only (Claude, GPT-4, etc.)
- [ ] Developers using LLM agents as assistants
- [ ] Developers who may not use LLM agents

**Your answer:**


### Q3: Should the template be "batteries included" or minimal?

Options:
- **Batteries included**: All features built-in (theming, i18n, plugins, etc.)
- **Minimal core + optional modules**: Core framework with add-on modules
- **Both**: Provide both a minimal and full-featured variant

**Your answer:**


---

## Architecture Decisions

### Q4: Dependency injection approach?

Options:
- **Current (ServiceLocator)**: Simple, string-based, Pydantic-aware
- **Type-safe Container**: Protocol-based resolution (recommended in docs)
- **Decorator-based**: Auto-registration via decorators
- **External library**: Use existing DI library (dependency_injector, punq, etc.)

**Your answer:**


### Q5: State management approach?

Options:
- **Current (Pydantic + manual)**: Explicit save/load, immutable updates
- **Reactive (signals)**: Auto-emit on property change
- **Redux-like**: Actions, reducers, single store
- **MobX-like**: Observables with automatic dependency tracking

**Your answer:**


### Q6: How much Qt abstraction?

Options:
- **Thin wrapper**: Directly use Qt, provide helpers
- **Framework**: Abstract Qt behind custom base classes
- **DSL**: Declarative UI definition (like React/Vue)

**Your answer:**


---

## Features

### Q7: Which features are must-have for v1?

Rate each (1=must have, 2=nice to have, 3=can skip):

- [ ] Theming system (dark/light themes)
- [ ] Keyboard shortcuts (customizable)
- [ ] Command palette (Ctrl+Shift+P)
- [ ] Panel system (activity bar + sidebar)
- [ ] Event bus (pub/sub)
- [ ] State persistence (save/restore)
- [ ] Internationalization (i18n)
- [ ] Undo/redo system
- [ ] Async task queue
- [ ] Plugin system
- [ ] MCP testing server
- [ ] Settings UI generator
- [ ] Drag and drop
- [ ] Accessibility (a11y)

**Your answer:**


### Q8: What document/content types should be supported out of the box?

Options:
- [ ] None (pure framework)
- [ ] Basic (text, images)
- [ ] Rich (PDF, markdown, code)
- [ ] Extensible renderer system (like current)

**Your answer:**


### Q9: What testing infrastructure is required?

Options:
- [ ] Unit tests only (pytest)
- [ ] Unit + integration (pytest-qt)
- [ ] Unit + integration + E2E (MCP server)
- [ ] Visual regression testing

**Your answer:**


---

## LLM Integration

### Q10: What level of LLM agent support?

Options:
- **Documentation only**: Good docs that LLMs can follow
- **Skills/commands**: Slash commands for common tasks
- **Subagents**: Specialized agents for different tasks
- **All of the above**

**Your answer:**


### Q11: Should the template include actual LLM API integration?

Options:
- **No**: Just patterns for building LLM-powered features
- **Echo service**: Mock service for testing
- **Generic interface**: Protocol for LLM services
- **Built-in providers**: OpenAI, Anthropic, local models

**Your answer:**


### Q12: MCP server scope?

Options:
- **Testing only**: Launch app, screenshot, inspect, interact
- **Development**: Also code generation, hot reload, debugging
- **Runtime**: LLM can control app during normal use

**Your answer:**


---

## Tooling & DX

### Q13: Package manager preference?

Options:
- **uv only**: Modern, fast, recommended
- **uv + pip fallback**: Support both
- **Poetry**: If you prefer it
- **Flexible**: Let users choose

**Your answer:**


### Q14: Code generation tools?

Should the template include scripts/tools for:
- [ ] Generating panel scaffolds
- [ ] Generating service scaffolds
- [ ] Generating viewmodel scaffolds
- [ ] Generating test scaffolds
- [ ] Icon search/lookup
- [ ] Theme preview

**Your answer:**


### Q15: Documentation format?

Options:
- **Markdown only**: CLAUDE.md, AGENTS.md, docs/*.md
- **Sphinx**: Full documentation site
- **MkDocs**: Material theme, search
- **Docusaurus**: If you prefer

**Your answer:**


---

## Naming & Branding

### Q16: What should the template be called?

Suggestions:
- `pyside6-llm-template`
- `qt-agent-template`
- `claude-qt-starter`
- `vscode-qt-template`
- Other: _______________

**Your answer:**


### Q17: Default app name in template?

What placeholder name for the generated app:
- `MyApp`
- `TemplateApp`
- `{{app_name}}` (replaced on init)
- Other: _______________

**Your answer:**


---

## Migration Path

### Q18: How to migrate colonial-gui to use the template?

Options:
- **Extract template first**: Create template, then refactor colonial-gui to use it
- **Template from colonial**: Generalize colonial-gui into template
- **Parallel development**: Keep both, share code via package

**Your answer:**


### Q19: What colonial-gui specific code should NOT go in template?

List features that are colonial-gui specific:
- [ ] Document renderers (PDF, image, etc.)
- [ ] Script execution system
- [ ] Task runner (subprocess execution)
- [ ] Chat/LLM integration
- [ ] Workspace/file tree
- [ ] PARES-specific features

**Your answer:**


---

## Additional Questions

### Q20: Any other requirements or preferences?

Add any additional requirements, preferences, or constraints:

**Your answer:**


---

## Summary (filled after answering)

Based on your answers, the template will:

1. **Scope**: [TBD based on Q1-Q3]
2. **Architecture**: [TBD based on Q4-Q6]
3. **Core features**: [TBD based on Q7-Q9]
4. **LLM support**: [TBD based on Q10-Q12]
5. **Tooling**: [TBD based on Q13-Q15]
6. **Name**: [TBD based on Q16-Q17]
7. **Migration**: [TBD based on Q18-Q19]
