# Testing Guide for CLS Scheduler

This directory contains comprehensive tests for the Central League Soccer Tie Pattern Generator.

## Quick Start

```bash
# Install pytest
uv add --dev pytest

# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run tests in parallel (faster)
uv add --dev pytest-xdist
uv run pytest -n auto
```

## Test Structure

### Test Files

- **[test_components.py](test_components.py)** - Unit tests for individual components
  - Data loading from CSV
  - Bracket seeding
  - Team constraint checking
  - Match constraints configuration

- **[test_quick_validation.py](test_quick_validation.py)** - Integration tests for Scenario 1
  - End-to-end schedule generation
  - Output formatting
  - Team distribution
  - Crossover game logic
  - Home/away balance

- **[test_all_scenarios.py](test_all_scenarios.py)** - Integration tests for all 8 scenarios
  - Scenario 0-7 comprehensive validation
  - Constraint satisfaction verification
  - Club conflict enforcement

- **[conftest.py](conftest.py)** - Shared pytest fixtures and configuration
  - Scenario file path fixtures
  - Custom markers
  - Common test utilities

### Test Fixtures

Test data files are in [fixtures/](fixtures/) directory:
- `scenario_0_teams.csv` - Simple round-robin
- `scenario_1_teams.csv` - Basic crossover
- `scenario_2_teams.csv` - Unbalanced tiers
- `scenario_3_teams.csv` - Club conflicts
- `scenario_4_teams.csv` - Complex multi-division
- `scenario_5_teams.csv` - Balanced Fall season
- `scenario_6_teams.csv` - Multiple conflicts
- `scenario_7_teams.csv` - Asymmetric tiers

See [fixtures/README.md](fixtures/README.md) for detailed scenario descriptions.

## Running Tests

### Run All Tests

```bash
uv run pytest
```

### Run Specific Test Files

```bash
# Unit tests only
uv run pytest tests/test_components.py -v

# Integration tests only
uv run pytest tests/test_quick_validation.py -v

# All scenario tests
uv run pytest tests/test_all_scenarios.py -v
```

### Run Specific Tests

```bash
# Run single test
uv run pytest tests/test_all_scenarios.py::test_scenario_0_simple_round_robin -v

# Run tests matching a pattern
uv run pytest -k "crossover" -v

# Run tests for specific scenario
uv run pytest -k "scenario_3" -v
```

### Run Tests by Marker

```bash
# Run only unit tests (fast)
uv run pytest -m unit -v

# Run only integration tests
uv run pytest -m integration -v

# Skip slow tests
uv run pytest -m "not slow" -v

# Skip geocoding tests
uv run pytest -m "not geocoding" -v
```

### Run with Coverage

```bash
# Install coverage plugin
uv add --dev pytest-cov

# Run with coverage report
uv run pytest --cov=cls_scheduler --cov-report=term-missing

# Generate HTML coverage report
uv run pytest --cov=cls_scheduler --cov-report=html
# Then open htmlcov/index.html
```

### Run in Parallel (Faster)

```bash
# Install parallel execution plugin
uv add --dev pytest-xdist

# Run tests in parallel (auto-detect CPU cores)
uv run pytest -n auto

# Run with specific number of workers
uv run pytest -n 4
```

## Test Markers

Tests are marked with custom markers for selective execution:

- `@pytest.mark.unit` - Fast unit tests (no I/O, no geocoding)
- `@pytest.mark.integration` - Integration tests (full scheduler execution)
- `@pytest.mark.slow` - Slow tests (may involve geocoding or large datasets)
- `@pytest.mark.geocoding` - Tests requiring geocoding API calls

Example usage:
```bash
# Run only fast unit tests
uv run pytest -m unit

# Run everything except slow tests
uv run pytest -m "not slow"
```

## Debugging Tests

### Run with Print Statements

```bash
# Show print() output during tests
uv run pytest -s

# Show print output and be verbose
uv run pytest -sv
```

### Stop on First Failure

```bash
uv run pytest -x
```

### Drop into Debugger on Failure

```bash
uv run pytest --pdb
```

### Run Last Failed Tests Only

```bash
# Run tests that failed last time
uv run pytest --lf

# Run failed tests first, then the rest
uv run pytest --ff
```

## Writing New Tests

### Unit Test Example

```python
import pytest
from cls_scheduler.models import Team, Gender

@pytest.mark.unit
def test_team_creation():
    """Test that teams can be created properly."""
    team = Team(
        team_id="T001",
        team_name="Test Team",
        club_name="Test Club",
        location="Test City, PA",
        gender=Gender.MALE,
        age="U12",
        tier=1,
        division_subgroup="A",
        target_games=5
    )

    assert team.team_name == "Test Team"
    assert team.tier == 1
```

### Integration Test Example

```python
import pytest
from cls_scheduler import generate_schedule

@pytest.mark.integration
def test_new_scenario(fixtures_dir):
    """Test a new scheduling scenario."""
    schedule = generate_schedule(
        str(fixtures_dir / "new_scenario.csv"),
        season="Spring",
        target_games=5
    )

    assert len(schedule.teams) > 0
    violations = schedule.validate()
    assert len(violations) == 0
```

## Continuous Integration

To run tests in CI/CD:

```bash
#!/bin/bash
# Install dependencies
uv sync

# Run tests with coverage
uv run pytest --cov=cls_scheduler --cov-report=xml --cov-report=term

# Exit with test result code
exit $?
```

## Test Organization Best Practices

1. **Unit tests** - Test individual functions/classes in isolation
   - Fast execution (< 1 second each)
   - No external dependencies (files, network, geocoding)
   - Use mocks/stubs for dependencies

2. **Integration tests** - Test complete workflows
   - Test actual CSV file loading
   - Test full schedule generation
   - Verify output files are created correctly

3. **Fixtures** - Use pytest fixtures for common setup
   - Defined in `conftest.py` for sharing across files
   - Scoped appropriately (`function`, `module`, `session`)

4. **Markers** - Tag tests for selective execution
   - Mark slow tests so they can be skipped during development
   - Mark tests by category (unit/integration/geocoding)

## Common Issues

### Import Errors

If you get import errors, ensure you've run:
```bash
uv sync
```

### Fixture Not Found

Fixtures defined in `conftest.py` are automatically available. Make sure:
- `conftest.py` is in the `tests/` directory
- You're running pytest from the project root

### Tests Pass Individually But Fail Together

This usually indicates:
- Shared state between tests (use fixtures to reset state)
- File system side effects (use `tmp_path` fixture)
- Global configuration changes (reset in teardown)

## Performance Tips

1. Use `pytest-xdist` for parallel execution:
   ```bash
   uv run pytest -n auto
   ```

2. Skip slow tests during development:
   ```bash
   uv run pytest -m "not slow"
   ```

3. Run only failed tests after fixes:
   ```bash
   uv run pytest --lf
   ```

4. Use `--durations` to find slow tests:
   ```bash
   uv run pytest --durations=10
   ```
