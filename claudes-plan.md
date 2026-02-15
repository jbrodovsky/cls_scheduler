# Implementation Plan: Central League Soccer Tie Pattern Generator

## Context

The Central League Soccer faces a complex scheduling challenge that standard round-robin tools cannot solve. League administrators currently spend ~2 weeks manually creating match schedules using pen and paper. This project automates the generation of "Tie Patterns" (skeletal match schedules) for multi-tier divisions while respecting strict constraints around game counts, tier crossover rules, club conflicts, and geographic distance.

**Why this change is needed:**
- Current manual process is time-consuming and error-prone
- About half of Central League divisions require custom scheduling beyond simple round-robin
- Team rosters change frequently until season start - need a re-runnable solver
- Geographic distance optimization reduces travel burden on families

**Problem complexity:**
- Each team must play exactly N games (Fall=8, Winter=6, Spring=5)
- Teams play within their tier first, then "crossover" to other tiers to fill remaining games
- Same-club teams cannot play each other (hard constraint)
- Home/away balance must be ~50/50
- Crossover games should minimize travel distance

**Current state:**
- Greenfield project: only a hello() function exists in src/cls_scheduler/
- Dependencies configured: geopy, haversine, pandas, notebook
- Sample data available: cleaned-data.csv with 495 teams
- No solver, distance calculator, or data loader implemented yet

## Implementation Approach

### Architecture: Graph-Based Constraint Satisfaction

Model teams as graph nodes and games as edges. Use a three-phase constructive greedy algorithm:

1. **Phase 1 - Intra-tier games**: Generate forced within-tier matchups (round-robin or partial)
2. **Phase 2 - Remaining capacity**: Calculate how many additional games each team needs
3. **Phase 3 - Crossover allocation**: Fill remaining slots with games against other tiers, optimized by distance

**Key algorithm features:**
- Most Constrained Variable (MCV) heuristic: Schedule teams with fewest valid opponents first
- Composite scoring: Balance distance, home/away ratio, and repeat opponents
- Early feasibility checking: Detect impossible constraints before scheduling
- Club conflict filtering: Exclude same-club matchups during opponent selection

### Module Structure

```
src/cls_scheduler/
├── models.py                   # Data models (Team, Game, Schedule, MatchConstraints)
├── data_loader.py              # CSV parsing and Team object creation
├── distance_calculator.py      # Geocoding and distance matrix generation
├── constraint_checker.py       # Hard constraint validation
├── scheduler.py               # Main graph-based scheduling engine
├── optimizer.py               # Composite scoring and home/away balancing
├── output_formatter.py        # GotSport CSV/string generation with bracket seeding
└── tests/
    ├── test_scenario_1.py     # Basic crossover test
    ├── test_scenario_3.py     # Club conflict test
    └── test_scenario_4.py     # Complex 8-game test
```

### Critical Files to Implement

**1. models.py** - Core data structures
- `Team` dataclass: team_id, team_name, club_name, location, gender, age, tier, division_subgroup, target_games, lat/lon
- `Game` dataclass: game_id, home_team, away_team, round_num, distance_miles, has_conflict
- `TeamGameStats`: Track game counts, home/away balance, opponent history
- `Schedule`: Container for teams, games, distance matrix, validation methods
- `MatchConstraints`: Configuration for season, target games, crossover rules

**Design decisions:**
- Immutable Teams (frozen=True) to prevent accidental modification during scheduling
- Team hashing support for efficient set/dict lookups
- Separate mutable stats (TeamGameStats) from immutable team data

**2. scheduler.py** - Main scheduling engine

Algorithm:
```
1. Initialize graph: nodes=teams, edges=potential games
2. Filter invalid edges (same team, club conflicts)
3. Generate intra-tier round-robin games
4. Update TeamGameStats for each assignment
5. While teams have remaining games:
   a. Select most constrained team (fewest valid opponents)
   b. Get valid crossover opponents (different tier, not same club)
   c. Score opponents by composite function (distance + balance + repeats)
   d. Assign game to best opponent
   e. Update stats and check feasibility
6. Validate final schedule
```

**Composite scoring function:**
```python
score = (distance * 2.0) + (repeat_penalty * 1.5) + (tier_gap * 0.5)
# Lower score = better matchup
# Weights tunable based on league priorities
```

**3. distance_calculator.py** - Geocoding and distance computation

Features:
- Geocoding with geopy.Nominatim (respects 1 req/sec rate limit)
- Persistent cache (geocode_cache.json) to avoid re-geocoding addresses
- Distance matrix using haversine formula: O(n²) precomputation
- Error handling: Fallback to club HQ coordinates or regional center
- Save distance_matrix.json for debugging and manual inspection

**4. constraint_checker.py** - Validation logic

Hard constraints to enforce:
- **Game count**: Every team must have exactly target_games (or report delta)
- **No self-play**: Team cannot play itself
- **Tier rules**: Respect intra-tier priority and crossover permissions
- **Club conflict**: Same club_name teams cannot play each other (or flag violation)

Composable design using Strategy pattern for extensibility.

**5. output_formatter.py** - GotSport export with bracket seeding

**Critical requirement**: Teams must be assigned bracket seeds (A1, A2, A3, B1, B2, etc.)

Output components:
1. **Division table** - Teams sorted by bracket and seed:
   ```
   Bracket A:
     A1: Radnor Red (Average Travel: 12.3 miles)
     A2: Swarthmore Eagles (Average Travel: 15.8 miles)
     A3: Lower Merion White (Average Travel: 9.2 miles)

   Bracket B:
     B1: Ridley Panthers (Average Travel: 18.4 miles)
     B2: Springfield Tigers (Average Travel: 22.1 miles)
   ```

2. **Schedule table** - Game listings:
   ```
   Round,Home Team,Goals,Goals,Away Team,Distance (mi)
   1,A1 (Radnor Red),-,-,A2 (Swarthmore Eagles),8.2
   1,B1 (Ridley Panthers),-,-,B2 (Springfield Tigers),6.5
   ```

3. **GotSport upload string** - Bracket seeding format:
   ```
   Day1,A1vA2,A3vB1,Day2,A2vA3,B1vB2,Day3,A1vA3,A2vB2
   ```

**Seeding algorithm:**
- Sort teams within each bracket/division by a seeding criterion (default: alphabetical by team name, or user-provided ranking)
- Assign sequential numbers: first team → seed 1, second team → seed 2, etc.
- Store mapping: Team → seed (e.g., "Radnor Red" → "A1")
- Use seeds in all output formats for consistency with GotSport requirements

**6. Test scenarios** - Validation against real requirements

**Scenario 1**: Basic crossover
- Tier 1 (3 teams) + Tier 2 (3 teams)
- 5 games per team (Spring season)
- Tier 1 plays 4 intra-tier (2 opponents × home/away) + 1 crossover to Tier 2
- Validate: Game count, tier rules, home/away balance

**Scenario 3**: Club conflict handling
- Radnor Red (Tier 1) and Radnor Black (Tier 2)
- 5 games per team
- Constraint: Radnor Red CANNOT play Radnor Black (same club)
- Validate: No club conflicts, correct crossover assignments

**Scenario 4**: Complex 8-game schedule
- Tier 2: 2 teams (Radnor Red, Swarthmore)
- Tier 3 White: X teams
- Tier 3 Blue: Y teams (includes Radnor Black, Ridley A, Ridley B)
- 8 games per team (Fall season)
- Constraints: Radnor Red ↮ Radnor Black, Ridley A ↮ Ridley B
- Validate: All constraints, distance optimization, home/away balance

### Edge Cases and Error Handling

**Edge Case 1: Impossible constraints**
- Example: 3-team division, 8 games required, no crossovers allowed
- Detection: Pre-check feasibility (max possible = (n-1) × 2 for round-robin)
- Handling: Raise clear error with explanation before attempting to schedule

**Edge Case 2: Club conflict deadlock**
- Example: Team needs 1 more game, only remaining opponent is same-club team
- Detection: During crossover allocation, check if all valid opponents exhausted
- Handling: Log warning, allow conflict with has_conflict=True flag in output

**Edge Case 3: Missing/invalid addresses**
- Example: Geocoding fails for "Phoenixville, PA" (too vague)
- Detection: geopy returns None or raises exception
- Handling: Use club HQ address as fallback, or regional center coordinates (39.9526, -75.1652 for Philadelphia area)

**Edge Case 4: Unbalanced home/away due to odd game count**
- Example: 5 games per team → impossible to achieve perfect 50/50 split
- Handling: Accept 3H/2A or 2H/3A as valid, optimize to minimize imbalance

### Data Flow

```
Input: cleaned-data.csv
  ↓
data_loader.py → List[Team]
  ↓
distance_calculator.py → Dict[(team_id, team_id), float]
  ↓
scheduler.py → Schedule (games + stats)
  ↓
constraint_checker.py → List[violations]
  ↓
output_formatter.py → upload_for_gotsport.csv + GotSport string
```

### Verification Plan

**How to test the implementation:**

1. **Unit tests**: Run `pytest tests/` to validate individual modules
   - Data loading: CSV parsing creates correct Team objects
   - Distance calculation: Haversine formula accurate, caching works
   - Constraint checking: Violations detected correctly

2. **Integration tests**: Run scenario tests
   - `pytest tests/test_scenario_1.py`: Basic crossover
   - `pytest tests/test_scenario_3.py`: Club conflicts
   - `pytest tests/test_scenario_4.py`: Complex 8-game schedule

3. **Manual validation**:
   - Load a scenario CSV: `uv run python -c "from cls_scheduler import Scheduler; ..."`
   - Inspect generated schedule visually
   - Verify GotSport upload string format matches expected pattern
   - Check division table sorted by seed
   - Confirm average travel distances reasonable

4. **Success criteria**:
   - All teams have exactly target_games (or clear error explaining why impossible)
   - No club conflicts (or flagged if unavoidable)
   - Tier crossover rules respected
   - Home/away balance within ±1 game for all teams
   - GotSport upload string uses bracket seeding format (A1vA2, not team names)
   - Division table sorted by bracket and seed

### Implementation Sequence

**Phase 1: Foundation** (Day 1)
- Implement models.py with Team, Game, Schedule, TeamGameStats, MatchConstraints
- Implement data_loader.py for CSV → Team objects
- Implement distance_calculator.py with geocoding cache and distance matrix
- Write unit tests for above modules
- **Deliverable**: Can load teams and compute distances

**Phase 2: Core Solver** (Day 2-3)
- Implement constraint_checker.py with hard constraint validation
- Implement scheduler.py with three-phase algorithm
- Implement optimizer.py with composite scoring function
- Write integration tests for scheduling pipeline
- **Deliverable**: Can generate valid schedules for simple scenarios

**Phase 3: Scenario Validation** (Day 4)
- Create test fixtures for Scenarios 1, 3, 4 (minimal CSV files)
- Implement scenario-specific tests with detailed assertions
- Debug edge cases discovered during testing
- Tune algorithm parameters (distance weights, repeat penalties)
- **Deliverable**: All scenarios pass validation

**Phase 4: Output and Polish** (Day 5)
- Implement output_formatter.py with bracket seeding logic
- Generate division table sorted by seed
- Generate schedule table with round assignments
- Generate GotSport upload string in correct format
- Add CLI interface (optional for MVP)
- **Deliverable**: Production-ready tool with correct output format

### Performance Expectations

- Small division (6 teams): < 1 second
- Medium division (20 teams): < 5 seconds
- Large division (50 teams): < 30 seconds

**Bottlenecks:**
- Geocoding: ~1 second per unique address (mitigated by caching)
- Distance matrix: O(n²) but acceptable for n < 100
- Constraint checking: O(n²) per game assignment (mitigated by indexed lookups)

### Risk Mitigation

**Risk 1: Geocoding rate limits**
- Mitigation: Aggressive caching in geocode_cache.json
- Fallback: Manually curated club → coordinates mapping

**Risk 2: Algorithm doesn't converge**
- Mitigation: Max iteration limit, detect infinite loops
- Fallback: Partial schedule with clear indication of unassigned games

**Risk 3: Poor schedule quality**
- Mitigation: Tunable weights in composite scoring function
- Fallback: Generate multiple schedules, score each, return best

## Critical Files for Implementation

1. **src/cls_scheduler/models.py** - Core data structures that everything depends on
2. **src/cls_scheduler/scheduler.py** - Main scheduling engine (the "brain")
3. **src/cls_scheduler/distance_calculator.py** - Geocoding and distance matrix with caching
4. **src/cls_scheduler/constraint_checker.py** - Hard constraint validation logic
5. **src/cls_scheduler/output_formatter.py** - GotSport CSV with bracket seeding format
6. **tests/test_scenario_4.py** - Most complex test; if this passes, simpler scenarios will too

## Success Metrics

**Must-have (MVP):**
- ✓ All teams have exactly target_games (or report why impossible)
- ✓ No club conflicts (or flagged if unavoidable)
- ✓ Tier crossover rules respected
- ✓ Scenarios 1, 3, 4 pass validation
- ✓ GotSport upload string uses bracket seeding format (A1vA2)
- ✓ Division table sorted by bracket and seed

**Nice-to-have (future):**
- ✓ Home/away balance within ±1 game for all teams
- ✓ Average travel distance < 20 miles for crossover games
- ✓ No team plays same opponent > 2 times
- ✓ Games distributed evenly across rounds (no bye weeks)
