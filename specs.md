Here is the **Hackathon Specification Document** for the *Central League Tie Pattern Generator*.

This is your roadmap for the weekend. It strips away the business fluff and focuses entirely on the logic you need to code to solve "Scenario 4" and impress your Dad.

### **Project Name:** Central League Matchup Engine (MVP)

**Objective:**
Automate the generation of "Tie Patterns" (Matchup Lists) for complex, multi-tier divisions where standard Round Robin fails. The tool must respect strict game counts, crossover rules, and club conflicts.

### GotSport Terms

GotSport uses the terms "Division", "Tier", and "Bracket". A given "League" (e.g., Central League) contains multiple "Divisions". A Division is a specific set of gender, age, and skill level (e.g. U12 Boys Tier 1). Each division contains multiple "Brackets" (e.g. groups) of teams typically denoted by a letter (e.g. A, B, C). A team is then assigned by seeding into a specific bracket (e.g. Radnor Red is the first team registered in U12 Boys Tier 1, Bracket A --> Radnor Red is U12 Boys 1 - Team A1). For a given GotSport "Division", we can upload a custom schedule that selects the teams from the bracket seeding. This upload takes the following format: "Day1,HomeTeamSeedvAwayTeamSeed,HomeTeam2vAwayTeam2,HomeTeam3vAwayTeam3,Day2,HomeTeamSeedvAwayTeamSeed,HomeTeam2vAwayTeam2,HomeTeam3vAwayTeam3". For a four team Bracket A, with teams A1, A2, A3, A4, a Round Robin schedule would be: "Day1,A1vA2,A3vA4,Day2,A1vA3,A2vA4,Day3,A1vA4,A2vA3,Day4,A2vA1,A4vA3,Day5,A3vA1,A4vA2,Day6,A4vA1,A3vA2"

### Desired output

The output of your script will be a CSV or XLSX file that contains the following:

1. A table of the teams in the division sorted by bracket, noting approximate average travel distance per team
2. A table of the generated schedule with columns: Round, Home Team, Goals, Goals, Away Team, Distance
3. An upload string that can be directly copied into GotSport's custom schedule upload field.

---

### **1. Input Data Structure**

You need a clean CSV file (`teams.csv`) to ingest the league structure.

**Required Columns:**

* Club Name,Team Name,Location,Gender,Age,Preferred Division,

* `Club Name`: Unique Identifier (e.g., 101).
* `Team Name`: String (e.g., "Radnor Red").
* `Location`: String, and address of a club's HQ or home field. Used for distance calculations.
* `Gender`: String (e.g., "RADNOR"). *Crucial for conflict avoidance.*
* `Age`: String, e.g., "U8", "U10"
* `Preferred Division`: Integer (1, 2, 3). *Defines skill bucket.* U8 ages are labeled either "Competitive" or "Developmental"


---

### **2. The Constraint Logic (The "Brain")**

Your script must solve for a graph  where nodes are Teams and edges are Games.

#### **A. Hard Constraints (Must satisfy or fail)**

1. **Game Count:** Every team *must* have exactly `Target_Games` edges (unless mathematically impossible, in which case report the delta).
2. **No Self-Play:** Team A cannot play Team A.
3. **Tier Rules (The "Scenario" Logic):**
* *Intra-Tier:* Teams in Tier  play other Tier  teams  times (usually 1 or 2).
* *Crossover:* Remaining games needed to reach `Target_Games` must be filled by opponents from Tier  (as defined by the specific scenario rules).


4. **Club Conflict:** Teams with the same `Club_ID` cannot play each other (unless explicitly allowed by a specific scenario override).

#### **B. Soft Constraints (Optimize for these)**

1. **Home/Away Balance:** Aim for a 50/50 split ().
* *Tie-Breaker:* If Tier 1 plays Tier 2, Tier 1 should arguably Host (or travel, depending on league culture. Ask Dad: "Who travels in crossovers?").


2. **Distance Minimization:** If Team A needs a crossover opponent, and can pick Team B (5 miles) or Team C (30 miles), pick Team B.
3. **Repeat Opponents:** Minimize playing the same team >2 times unless required by small division size.

---

### **3. The Scenarios (Test Cases)**

Your code must pass these specific tests defined in the doc:

* **Scenario 1 (The Basic Crossover):**
* *Setup:* Tier 1 (3 teams), Tier 2 (3 teams).
* *Rule:* Tier 1 plays internal Round Robin (Home/Away) + 1 Crossover vs Tier 2.
* *Output:* 5 Games Total per team.


* **Scenario 3 (The Club Conflict):**
* *Setup:* Radnor Red (Tier 1) and Radnor Black (Tier 2).
* *Rule:* Same structure as Scenario 2, but Radnor Red **cannot** match with Radnor Black for their crossover game.


* **Scenario 4 (The Nightmare - 8 Game Schedule):**
* *Setup:*
* **Tier 2:** 2 Teams (Radnor Red, Swarthmore).
* **Tier 3 White:** X Teams.
* **Tier 3 Blue:** Y Teams (contains Radnor Black, Ridley A, Ridley B).


* *Rules:*
* Radnor Red plays Swarthmore 2x (Home/Away).
* Radnor Red fills remaining 6 games vs Tier 3 teams.
* **Constraint:** Radnor Red CANNOT play Radnor Black.
* **Constraint:** Ridley A CANNOT play Ridley B.
