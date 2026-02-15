# Test Scenarios for Central League Tie Pattern Generator

This directory contains test fixture CSV files representing different scheduling scenarios the solver must handle.

## Scenario Descriptions

### Scenario 0: Simple Round-Robin (8 games)

**File:** `scenario_0_teams.csv`

**Setup:**

- Tier 1 only: 5 teams (Radnor Red, Haverford Hawks, Marple Mustangs, Springfield Tigers, Ridley Panthers)
- All teams geographically close (Delaware County, PA area)

**Rules:**

- Pure round-robin within single tier
- Each team plays every other team twice (home and away)
- 5 teams × 2 (home/away) = 8 games per team (4 opponents × 2)
- No crossover games, no tier complexity

**Tests:**

- Baseline round-robin algorithm
- Fall season (8 games)
- Home/away balance
- No club conflicts
- Geographic clustering (minimal travel)

**Why This Matters:** This is the simplest possible scenario - the foundation before adding crossover complexity. If the solver can't handle this, it won't handle anything else.

---

### Scenario 1: Basic Crossover (5 games)

**File:** `scenario_1_teams.csv`

**Setup:**

- Tier 1: 3 teams (Radnor Red, Haverford Hawks, Swarthmore Eagles)
- Tier 2: 3 teams (Concord Wolves, Ridley Panthers, Springfield Tigers)

**Rules:**

- Each Tier 1 team plays home/away vs other Tier 1 teams (4 games)
- Each Tier 1 team plays 1 crossover game vs a Tier 2 team (1 game)
- Total: 5 games per team

**Tests:** Basic intra-tier round-robin + minimal crossover functionality

---

### Scenario 2: Unbalanced Tiers (5 games)

**File:** `scenario_2_teams.csv`

**Setup:**

- Tier 1: 5 teams (Radnor Red, Swarthmore, Lower Merion, West Mont, Coventry)
- Tier 2: 3 teams (Ridley, Rose Tree, Marple)

**Rules:**

- Tier 2 teams play home/away vs all Tier 2 teams (4 games)
- Each Tier 2 team plays 1 crossover vs a Tier 1 team (1 game)
- Tier 1 teams play other Tier 1 teams at least once
- 3 Tier 1 teams get crossover games, 2 do not
- Total: 5 games per team

**Tests:** Unbalanced team counts between tiers, selective crossover assignment

---

### Scenario 3: Club Conflict Handling (5 games)

**File:** `scenario_3_teams.csv`

**Setup:**

- Tier 1: 5 teams (Radnor Red, Swarthmore, Lower Merion, West Mont, Coventry)
- Tier 2: 4 teams (Ridley, Rose Tree, Marple, Radnor Black)

**Critical Constraint:**

- **Radnor Red (Tier 1) CANNOT play Radnor Black (Tier 2)** - same club conflict

**Rules:**

- Same as Scenario 2, but with club conflict enforcement
- Crossover assignments must avoid same-club matchups

**Tests:** Club conflict detection and avoidance in crossover game assignment

---

### Scenario 4: Complex Multi-Division (8 games)

**File:** `scenario_4_teams.csv`

**Setup:**

- Tier 2: 2 teams (Radnor Red, Swarthmore)
- Tier 3 White: 3 teams (Ridley Green, Rose Tree, Radnor Black)
- Tier 3 Blue: 3 teams (Ridley Orange, Octorara, Greater Chester)

**Critical Constraints:**

- **Radnor Red CANNOT play Radnor Black** (same club)
- **Ridley Green CANNOT play Ridley Orange** (same club)

**Rules:**

- Radnor Red plays Swarthmore 2x (home/away) = 2 games
- Remaining 6 games filled with Tier 3 crossover opponents
- Total: 8 games per team (Fall season)

**Tests:**

- Fall season (8 games)
- Multiple division brackets within same tier
- Multiple club conflicts
- Heavy crossover dependency

---

### Scenario 5: Balanced Fall Season (8 games)

**File:** `scenario_5_teams.csv`

**Setup:**

- Tier 1: 4 teams (Radnor Red, Haverford, Swarthmore, Lower Merion)
- Tier 2: 4 teams (Concord, Ridley, Springfield, Marple)

**Rules:**

- Fall season: 8 games per team
- Balanced tier sizes
- Mix of intra-tier and crossover games

**Tests:**

- Fall season game count (8)
- Balanced tier scheduling
- Home/away balance with even game count

---

### Scenario 6: Multiple Club Conflicts (6 games)

**File:** `scenario_6_teams.csv`

**Setup:**

- Tier 1: 3 teams (Radnor Red, Radnor White, Ridley A)
- Tier 2: 4 teams (Ridley B, Swarthmore Black, Radnor Black, Lower Merion Blue)

**Critical Constraints:**

- **Radnor Red, Radnor White, Radnor Black** - 3 teams from same club across 2 tiers
- **Ridley A, Ridley B** - 2 teams from same club across 2 tiers

**Rules:**

- Winter season: 6 games per team
- Multiple same-club teams must avoid each other

**Tests:**

- Winter season (6 games)
- Multiple teams from same club in different tiers
- Complex conflict graph resolution

---

### Scenario 7: Asymmetric Tiers (5 games, Girls)

**File:** `scenario_7_teams.csv`

**Setup:**

- Tier 1: 2 teams (Radnor Red, Haverford Hawks) - FEMALE
- Tier 2: 5 teams (Lower Merion, Ridley, Swarthmore, Marple, Springfield)

**Rules:**

- Spring season: 5 games
- Very small Tier 1 (only 2 teams)
- Tier 1 teams must fill most games with crossovers
- Tests gender field (female teams)

**Tests:**

- Spring season (5 games)
- Asymmetric tier sizes (2 vs 5)
- Heavy crossover dependency for smaller tier
- Female division

---

### Scenario 8: Single divsion distance vs diversity

File: scenario_8_teams.csv

Setup:

- Tier 2: 6 teams, geographically dispersed

Rules:

- Fall season (8 games)
- Must balance home and away games (each team should have four of each)

Tests:

- Robust grouping and scheduling via configurable tiebreaker
- Travel distance must be minimized by either breaking the division into two more geographically closer brackets (Bracket A & B) or maintaining a single bracket without a round-robin schedule.

---

### Scenario 9: Single Division club conflicts (8 games)

File: `scenario_9_teams.csv`

Setup:

- Tier 2: 6 teams, 5 clubs (one club has an A and B team)

Rules:

- Fall season: 8 games
- A and B team should not play each other

Tests:

- Robust grouping and or scheduling deconflict via tiebreaker
- Should minimize travel distance and ensure A and B team don't play each other
- Acceptable output should minimize travel distance overall across all six teams matchups via a configurable tiebreaking flag:  either by splitting the divsion into two brackets and having some inter-bracket games (solve for distance first: --distance) or by minimizing distance while maximizing the diversity of teams played (e.g. not neccessarily playing home-and-away for every pairing; --diversity).

---

## Common Test Patterns

Each scenario tests combinations of:

1. **Season Length**: Spring (5), Winter (6), Fall (8)
2. **Tier Balance**: Equal teams vs unbalanced
3. **Club Conflicts**: No conflicts vs single vs multiple
4. **Crossover Intensity**: None vs minimal vs heavy crossover games
5. **Gender**: Male (m) and Female (f) divisions

## Expected Solver Behavior

The solver should:

1. Satisfy exact game count for all teams
2. Respect club conflict hard constraints
3. Minimize total travel distance for crossover games
4. Balance home/away games (~50/50)
5. Avoid excessive repeat opponents (max 2x per opponent)