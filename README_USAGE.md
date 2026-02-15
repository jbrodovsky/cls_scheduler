# Central League Soccer Tie Pattern Generator - Usage Guide

## ✅ Implementation Complete!

All core modules have been implemented and tested:
- ✅ Data models (Team, Game, Schedule, Constraints)
- ✅ CSV data loading with bracket seeding
- ✅ Geocoding and distance calculation (with caching)
- ✅ Constraint validation (game count, club conflicts, tier rules)
- ✅ Three-phase scheduling algorithm
- ✅ GotSport output formatting with bracket seeding (A1vA2 format)

## Quick Start

### Run the Demo

```bash
python3 demo.py
```

This will:
1. Load the Scenario 1 test data (6 teams, 2 tiers)
2. Generate a 5-game schedule
3. Save output files to `output/`
4. Display the GotSport upload string

### Run Component Tests

```bash
python3 tests/test_components.py
```

Validates:
- CSV data loading
- Bracket seeding
- Team constraint checking
- Match constraints configuration

## Usage

### Simple Example

```python
from cls_scheduler import generate_schedule, format_schedule

# Generate schedule
schedule = generate_schedule(
    "teams.csv",
    season="Spring",  # Fall=8, Winter=6, Spring=5 games
    target_games=5
)

# Format and save output
upload_string = format_schedule(
    schedule,
    output_csv="schedule.csv",
    output_report="schedule_report.txt"
)

print(f"GotSport Upload String: {upload_string}")
```

### Filtering Teams

```python
# Only U12 Boys Tier 1
schedule = generate_schedule(
    "teams.csv",
    season="Fall",
    gender="m",    # "m" or "f"
    age="U12",     # "U8", "U10", "U12", etc.
    tier=1         # 1-6
)
```

### Advanced Usage

```python
from cls_scheduler import (
    load_teams_from_csv,
    assign_bracket_seeds,
    compute_distances_for_teams,
    Scheduler,
    MatchConstraints,
    Season
)

# Load and prepare teams
teams = load_teams_from_csv("teams.csv")
teams = assign_bracket_seeds(teams, seed_by="team_name")
teams, distances = compute_distances_for_teams(teams)

# Configure constraints
constraints = MatchConstraints(
    season=Season.FALL,
    target_games=8,
    allow_club_conflicts=False,
    tier_crossover_rules={1: [1, 2], 2: [1, 2, 3]}
)

# Generate schedule
scheduler = Scheduler(teams, constraints, distances)
schedule = scheduler.generate_schedule()

# Check for violations
violations = schedule.validate()
if violations:
    for v in violations:
        print(f"⚠️  {v}")
```

## CSV Input Format

The input CSV must have these columns:
```
Club Name,Team Name,Location,Gender,Age,Preferred Division,
```

Example:
```csv
Radnor SC,Radnor Red,"831 South Valley Forge Road, Devon, PA",m,U12,Tier 1,
Haverford SC,Hawks,"9000 Parkview Drive, Haverford PA",m,U12,Tier 1,
```

### Column Descriptions

- **Club Name**: Parent organization (used for conflict detection)
- **Team Name**: Display name for the team
- **Location**: Full address for geocoding
- **Gender**: "m" (male) or "f" (female)
- **Age**: Age group ("U8", "U10", "U12", etc.)
- **Preferred Division**: Tier level ("Tier 1", "Tier 2", "Competitive", "Developmental")

## Output Files

### 1. Schedule CSV (`schedule.csv`)

```csv
Round,Home Team,Home Seed,Away Team,Away Seed,Distance (mi),Club Conflict
1,Radnor Red,A1,Haverford Hawks,A2,8.24,NO
1,Swarthmore Eagles,A3,Concord Wolves,A4,12.35,NO
```

### 2. Schedule Report (`schedule_report.txt`)

Contains:
- Division table with teams sorted by bracket and seed
- Complete schedule with game details
- GotSport upload string
- Constraint violations (if any)

### 3. GotSport Upload String

Format: `Day1,A1vA2,A3vA4,Day2,A2vA3,B1vB2`

Example:
```
Day1,A1vA2,A3vA4,A5vA6,Day2,A1vA3,A2vA5,A4vA6,Day3,A1vA4,A2vA6,A3vA5
```

This string can be directly pasted into GotSport's custom schedule upload field.

## How It Works

### Three-Phase Algorithm

**Phase 1: Intra-Tier Games**
- Generates round-robin matchups within each tier/bracket
- Ensures teams play others in their tier first

**Phase 2: Remaining Capacity**
- Calculates how many more games each team needs
- Validates feasibility

**Phase 3: Crossover Games**
- Uses Most Constrained Variable (MCV) heuristic
- Selects opponents using composite scoring:
  - Distance (2x weight) - prefer closer teams
  - Repeat penalty (1.5x) - avoid playing same team >2 times
  - Tier gap (0.5x) - prefer closer tier matches

### Constraints

**Hard Constraints** (must satisfy):
- ✓ Game count: Each team plays exactly `target_games`
- ✓ No self-play: Team cannot play itself
- ✓ Club conflicts: Same-club teams cannot play (unless allowed)
- ✓ Tier rules: Respect crossover permissions

**Soft Constraints** (optimize for):
- ✓ Home/away balance: ~50/50 split
- ✓ Distance minimization: Prefer closer crossover opponents
- ✓ Repeat opponents: Limit playing same team >2 times

## Performance

Expected performance:
- **Small division (6 teams)**: < 10 seconds (including geocoding)
- **Medium division (20 teams)**: < 30 seconds
- **Large division (50 teams)**: < 2 minutes

Geocoding is cached in `geocode_cache.json` - subsequent runs are much faster.

## Test Scenarios

### Scenario 1: Basic Crossover
- 2 tiers (3 teams each)
- 5 games per team (Spring season)
- Tier 1 plays 4 intra-tier + 1 crossover to Tier 2
- **Test file**: `tests/fixtures/scenario_1_teams.csv`

### Scenario 3: Club Conflict Handling
- Radnor Red (Tier 1) and Radnor Black (Tier 2)
- Must NOT play each other (same club)
- Validates club conflict detection works

### Scenario 4: Complex 8-Game Schedule
- Tier 2: 2 teams (Radnor Red, Swarthmore)
- Tier 3 White + Tier 3 Blue: Multiple teams
- Multiple club conflicts (Radnor + Ridley teams)
- 8 games per team (Fall season)

## Troubleshooting

### Geocoding Issues

If geocoding fails or is slow:
- Check `geocode_cache.json` for cached addresses
- Verify address format is detailed enough
- Wait 1-2 seconds between API calls (Nominatim rate limit)

### Constraint Violations

If schedule has violations:
1. Check if game count is mathematically possible:
   - Max intra-tier games = (n-1) × 2
   - Ensure crossover tiers are configured
2. Verify tier crossover rules allow enough opponents
3. Check for excessive club conflicts

### Performance Issues

If generation is slow:
- Use filters to reduce team count
- Pre-populate `geocode_cache.json` with known addresses
- Increase logging to see progress: `logging.basicConfig(level=logging.DEBUG)`

## Next Steps

### Future Enhancements

- [ ] Add round balancing (distribute games evenly across weeks)
- [ ] Support for manual overrides/constraints
- [ ] Web UI for schedule visualization
- [ ] Multi-season optimization (avoid repeat matchups from previous season)
- [ ] Export to additional formats (Excel, PDF)

### Testing More Scenarios

Create your own test CSV files in `tests/fixtures/` and run:

```python
schedule = generate_schedule(
    "tests/fixtures/my_scenario.csv",
    season="Fall",
    target_games=8
)
```

## Support

For issues or questions:
- Check `claudes-plan.md` for implementation details
- Review `specs.md` for requirements and scenarios
- See `CLAUDE.md` for project architecture

---

**Built with**: Python 3.13, geopy, pandas, haversine
**License**: See project repository
