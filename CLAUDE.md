# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Central League Soccer Tie Pattern Generator - Automates the generation of match schedules ("Tie Patterns") for multi-tier soccer league divisions where standard round-robin scheduling fails. The tool must respect strict game counts, crossover rules between competitive tiers, club conflicts, and geographic distance optimization.

### Key Concepts

- **Tie Pattern**: A skeletal match schedule structure (Home vs Away matchups) that is created before assigning specific teams
- **Tiers**: Competitive skill levels (Tier 1 = highest, Tier 6 = lowest). Teams can only play within their tier or designated crossover tiers
- **Division/Bracket**: Subdivisions within a tier (labeled A, B, C or by colors like Red, White, Blue)
- **Crossover Games**: Matches between teams from different tiers (e.g., Tier 1 team vs Tier 2 team)
- **Club Conflict**: Teams from the same club (same Club_ID) cannot play each other

### Problem Domain

This solves a complex constraint satisfaction problem where:
- Each team must play exactly N games (target game count varies by season: Fall=8, Winter=6, Spring=5)
- Home/away balance must be maintained (~50/50 split)
- Same-club teams cannot play each other (hard constraint)
- Geographic distance should be minimized for crossover games
- Tier-specific rules determine which teams can play (intra-tier vs crossover)

## Development Setup

**Package Manager**: This project uses `uv` (NOT pip or poetry)

```bash
# Install dependencies
uv sync

# Run Python in the project environment
uv run python

# Run Jupyter notebook
uv run jupyter notebook
```

## Key Test Scenarios

The scheduler must handle these specific scenarios (defined in specs.md):

- **Scenario 1**: Basic crossover - 2 tiers (3 teams each), 5 games total, intra-tier home/away + 1 crossover
- **Scenario 3**: Club conflict handling - Radnor Red (Tier 1) and Radnor Black (Tier 2) cannot play each other
- **Scenario 4**: Complex 8-game schedule with Tier 2 (2 teams) + Tier 3 White/Blue, multiple club conflicts (Radnor + Ridley teams)

## Architecture

### Constraint Logic (Graph-Based Solver)

The scheduler models teams as graph nodes and games as edges, solving with:

**Hard Constraints** (must satisfy):
1. Game Count: Every team must have exactly `Target_Games` edges
2. No Self-Play: Team cannot play itself
3. Tier Rules: Intra-tier games first, then crossover games to fill remaining slots
4. Club Conflict: Same `Club_ID` teams cannot play each other

**Soft Constraints** (optimize for):
1. Home/Away Balance: Aim for 50/50 split
2. Distance Minimization: Prefer geographically closer crossover opponents
3. Repeat Opponents: Minimize playing same team >2 times

### Data Flow

1. **Input**: `teams.csv` with columns: Team_ID, Team_Name, Club_ID, Tier, Division_Subgroup, Target_Games, Address
2. **Distance Calculation**: Use geopy/haversine to build `distance_matrix.json` from team addresses
3. **Solver**:
   - Loop 1: Generate forced intra-tier games
   - Loop 2: Calculate remaining games needed per team
   - Loop 3: Fill with crossover games, sorted by distance, filtered by club conflicts
4. **Output**: `upload_for_gotsport.csv` with columns: Game_ID, Home_Team_Name, Away_Team_Name, Round_Num, Distance_Miles, Conflict_Flag

## Important Notes

- Geographic distance is calculated using actual addresses (geocoding via geopy)
- The number of games is the PRIMARY constraint - schedule must satisfy target game count first
- About half of Central League divisions require this custom scheduling (the other half use simple round-robin)
- Changes to team rosters happen frequently up until season start - solver must be re-runnable

## Project Structure & Module Organization
- `src/cls_scheduler/`: Python package source (currently minimal, contains `__init__.py`).
- `specs.md`: Project requirements and scenario definitions for the matchup engine.
- `notes.ipynb`: Exploratory work and prototyping.
- `cleaned-data.csv`, `raw data.ods`: Input data artifacts used during exploration.
- `pyproject.toml` and `uv.lock`: Dependency and build metadata.

## Build, Test, and Development Commands
- `uv sync`: Install project dependencies from `pyproject.toml`/`uv.lock`.
- `uv run python -c "from cls_scheduler import hello; print(hello())"`: Quick sanity check that the package imports.
- `uv run jupyter notebook`: Open the notebook environment if working in `notes.ipynb`.

No dedicated build step is configured yet. If you add CLI entry points or scripts, document them here.

## Coding Style & Naming Conventions
- Follow PEP 8: 4-space indentation, `snake_case` for functions/variables, `PascalCase` for classes.
- Type hints are encouraged; `py.typed` is present to mark the package as typed.
- No formatter or linter is configured yet. If you add one (e.g., Ruff or Black), update this section with exact commands.

## Testing Guidelines
- No test framework or `tests/` directory exists yet.
- If you add tests, prefer `pytest` with files named `test_*.py` and place them under `tests/`.
- Add a short “how to run tests” command here once configured.

## Commit & Pull Request Guidelines
- This repository has no commit history yet, so no established commit message convention.
- Suggested format: short, imperative summaries (e.g., `Add crossover matcher for Scenario 4`).
- PRs should include: a concise summary, test status (even if manual), and references to relevant scenarios in `specs.md`.

## Configuration & Data Notes
- Keep sample inputs in CSV/ODS files at the repo root; document any new data files and their schema.
- If you add configuration (e.g., `.env`), provide a template and avoid committing secrets.
