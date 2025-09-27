# py-singularity

A Python monorepo using `uv` and `hatch` for modern Python development.

## Features

- **uv**: Fast Python package installer and resolver
- **hatch**: Modern Python project management
- **Taskfile**: Easy command execution
- **Pre-commit hooks**: Code quality automation
- **Type checking**: MyPy integration
- **Testing**: Pytest with coverage
- **Code formatting**: Black and isort

## Quick Start

### Prerequisites

- Python 3.8+
- [uv](https://github.com/astral-sh/uv) - Install with: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- [Task](https://taskfile.dev/) - Install with: `brew install go-task/tap/go-task` (macOS) or see [installation guide](https://taskfile.dev/installation/)

### Setup

1. **Clone and setup the environment:**
   ```bash
   git clone <your-repo-url>
   cd py-singularity
   task dev-setup
   ```

2. **Activate the virtual environment:**
   ```bash
   task shell
   # or
   uv shell
   ```

## Development Commands

Use `task` to run common development commands:

### Setup & Installation
- `task install` - Install dependencies
- `task install-dev` - Install development dependencies
- `task dev-setup` - Complete development setup

### Code Quality
- `task lint` - Run linting checks
- `task lint-fix` - Fix linting issues automatically
- `task format` - Format code with black and isort
- `task type-check` - Run type checking with mypy
- `task check` - Run all checks (lint, type-check, test)

### Testing
- `task test` - Run tests
- `task test-cov` - Run tests with coverage
- `task test-watch` - Run tests in watch mode

### Build & Distribution
- `task build` - Build the package
- `task clean` - Clean build artifacts

### Project Management
- `task new-package <name>` - Create a new package in the monorepo
- `task deps` - Show dependency tree
- `task outdated` - Check for outdated dependencies

### Utilities
- `task shell` - Activate virtual environment
- `task pre-commit` - Run pre-commit hooks
- `task` - Show all available tasks

## Project Structure

```
py-singularity/
├── src/
│   └── py_singularity/     # Main package
├── packages/               # Additional packages
├── tests/                  # Test files
├── docs/                   # Documentation
├── pyproject.toml          # Project configuration
├── Taskfile.yml            # Task definitions
└── README.md               # This file
```

## Adding New Packages

To add a new package to the monorepo:

```bash
task new-package my-new-package
```

This creates:
- `packages/my-new-package/src/my_new_package/`
- `packages/my-new-package/tests/`

## Development Workflow

1. **Start development:**
   ```bash
   task dev-setup
   task shell
   ```

2. **Make changes and run checks:**
   ```bash
   task check
   ```

3. **Before committing:**
   ```bash
   task pre-commit
   ```

## Configuration

### uv Configuration
The project uses `uv` for fast dependency management. Configuration is in `pyproject.toml`.

### hatch Configuration
`hatch` provides environment management and build tools. Multiple environments are configured:
- `default`: Development environment with testing tools
- `lint`: Code quality tools
- `typecheck`: Type checking tools
- `test`: Testing environment

### Pre-commit Hooks
Pre-commit hooks are configured to run:
- Black (code formatting)
- isort (import sorting)
- Flake8 (linting)
- MyPy (type checking)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run `task check` to ensure quality
5. Submit a pull request

## License

MIT License - see LICENSE file for details.