Tie Pattern Generator Project

**Purpose:** 

To create scope of work for the Tie Pattern Generator Project

**Description:**

For scheduling soccer matches, the software package (GotSport) uses Tie Patterns to create weekly game schedules. These Tie Patterns are based on the number of teams in a division and the number of games each team is to play.  It is a ‘skeleton’ structure that is created where each team is then substituted within the pattern to create the final schedule.

For example:

There is a division of four teams (Team A1, Team A2, Team A3 and Team A4) and we want to create a three game schedule for this division.  The Tie Pattern for this division would look like this:

| Week | Home Team | Away Team |
| :---- | :---- | :---- |
| 1 | A1 | A2 |
| 1 | A3 | A4 |
| 2 | A2 | A3 |
| 2 | A4 | A1 |
| 3 | A1 | A3 |
| 3 | A2 | A4 |

The end product of this project is to create a tool that will generate Tie Patterns based on user specific input.  

**Definitions:**

**Gender-** these would be either Male or Female categories. There is no gender crossover, Boys play Boys, Girls play Girls.

**Age Group-** teams are grouped by the ages- i.e. U13 is Under 13 years old, U12 is Under 12 years old, etc.

**Tier-** teams will be grouped according to the competitive level within the gender and age group.  These are Tier 1 (highest level of competition) through Tier 6 (lowest level of competition). Historically, there are also situations where tiers will be combined to create a viable grouping.  For example, if Tier 1 has 3 teams and Tier 2 has 3 teams, they will be combined to form combined Tier 1 & 2 division.

**Division/Bracket-** within a Tier, it may be further subdivided into divisions or brackets.  For example, Tier 1 may have TWO divisions or brackets--- usually these are referred to by color (Red, White, Blue, Black, Green, etc). A division would be fully described as Boys U10 Tier 3 Red division

**Games per Season-** each season has a different number of games per season.  

* Fall is 8   
* Winter is 6  
* Spring is 5 

**Home and Away Balance-** Normally each team will have equal number of HOME games and AWAY games.  In some cases, the number of home versus away games is NOT balanced due to:

* There is an odd number of games   
* A team is playing ALL away games (either no home fields available OR their location is such that the travel distance is too great to get to their fields)  
* A team is playing MOST of their games AWAY (again this is usually due to the locations of teams/clubs within a division/tier)

Crossover Games- In certain scenarios, there will be teams in Tier 1 playing teams in Tier 2 or teams in Tier 3 Red will be playing teams in Tier 3 White and so forth.  These are called “crossover games”.

**User Inputs:**

The user input will include the following parameters:

* Number of brackets- one or more  
* Number of teams (A1, A2, A3, A4, etc.)   
  * If only 1 bracket, teams are labeled A1, A2, A3, etc.    
  * If there are 2 brackets or more, teams will be labeled A1, A2, A3, and then B1, B2, B3, etc. Third bracket would be C1, C2, C3, etc.  
  * How many teams in each bracket- bracket A could have 5 teams, bracket B could have the same/more/less teams than bracket A  
* Number of games to be played by each team  
* Number of weeks of games in the season. That is usually 2 more weeks than the number of games in the season to build in for cancellations.   
* Restrictions (i.e. Team A cannot play Team B, Team C cannot play Team D, etc.).  There can be multiple restrictions per bracket division based on:

Below are some examples for the more complex scenarios (note for all of these scenarios gender is excluded for simplicity).  For all examples, the desire is to balance home/away games.  In a 5 game schedule, of course, this is not possible.

**Scenario 1:**

We want to create a 5 game schedule for a combined tier grouping as follows:

**Tier 1				Tier 2**

Radnor				Ridley

Swarthmore			Rose Tree

Lower Merion			Marple

Each team in Tier 1 would play home/away with the two other teams in their tier, plus one crossover game versus a team in Tier 2\.

For example, Radnor plays home/away vs Swarthmore, Lower Merion and then one game vs Ridley

**Scenario 2:**

Variation of Scenario 1 however with a different balance of teams as below:

**Tier 1				Tier 2**

Radnor				Ridley

Swarthmore			Rose Tree

Lower Merion			Marple

West Mont

Coventry

Each team needs 5 games, so Tier 2 teams play home/away versus all teams in their tier, plus each team plays a crossover game versus one team in Tier 1\.  For Tier 1 teams, all teams play each other at least once.  However, 3 Tier 1 teams play crossover games and 2 do not.

**Scenario 3:**

Variation of Scenario 2, however two Radnor teams. One in Tier 1 and one in Tier 2 as below:

**Tier 1				Tier 2**

Radnor Red			Ridley

Swarthmore			Rose Tree

Lower Merion			Marple

West Mont			Radnor Black

Coventry

Again, each team plays 5 games, except for the 

**Scenario 4:**

 In this scenario, we have an **EIGHT** game schedule with the Tiers created as below.  Radnor Red would play Swarthmore home/away for 2 games and then they would play crossover games versus teams in the Tier 3 divisions.  They would NOT play the Radnor Black team.  Similarly, in Tier 3 White and Blue, the two Ridley teams would not play each other.

**Tier 2				Tier 3- White		Tier 3- Blue**

Radnor Red			Ridley Green		Ridley Orange

Swarthmore			Rose Tree		Octorara

				Radnor Black		Greater Chester

Questions

Teams register and upload rosters etc in GotSport, request Tier.

Questions:

1. How are you currently solving this more complex match-making problem? Walk me through your current workflow.

Manually on pen and paper, matrix, week by week. Manually enter a completed schedule.

2. Is match-making (Match \#123: A vs B at A's home field) separate from scheduling (Match \#123 is on Sept 12 at 9am)?

League assigns date (weekly). Clubs assign fields, days, and times. More weeks in the schedule than matches. (\~10 weeks for padding)

3. How long does solving the match-making take you? How long does scheduling take you? What is the time between registration closing and the league schedule being uploaded to GotSoccer, and sent to clubs and referee assignors?

Two weeks. Registration closes for Spring 2027 February 20th. Initial brackets are up Feb 13th. Appeals (changes in tier) due by the 28th. Teams get added late due to deadlines, other leagues not filling up. All are welcome. Any team that wants to play can. Changes are entered up until the day of the first game. Once the season begins the schedule is largely set save for some manual adjustments due to unforeseen consequences (team folds, club loses access to its home facility, etc.).

4. Why haven't GotSport or Diamond Scheduler (have you tried Diamond Scheduler?) solved this? Is this a problem faced only by the Central League or do you know of other leagues/competitions facing the same or similar problems?

Used several different systems for league management. GotSport integrates both scheduling and rostering. EPYSA is on GotSport. Very custom Central League problem. The customized schedule was part of the initial appeal of Central League Soccer. Competitive level and geography. Now the appeal is CLS doesn’t make things difficult for clubs (“good customer service”) and they’ve plateaued in club membership and are looking simply to sustain and make their operations less painful and manual. Other leagues don’t do this because it’s very time consuming. They might if it was less hard to do. EDP the like care more about competitive games. 

5. Tiers are broken down by skill level. How and when is this determined (at the start of a year or the start of a season)? What are the criteria?

Start of every season. Manually determined. We think we should be in the better division. 

6. Within a tier how do you determine divisions and further breakdowns? Location/distance? Number of games? What is the order of precedence? Is separating multiple teams from the same club in the same tier preferred over considering travel distance? Ex: four equidistant clubs in the same tier each with an A & B team (8 teams total). Would you group all the A teams together and all the B teams? Two divisions of two clubs?

Sort teams by gender, age, competitive level then distance. As best as possible. CAn sometimes keep the club teams in the same division so long as they don’t play each other.

7. How do you handle groupings and matches in tiers/groups/divisions where a simple round-robin would exceed the number of games for the season? Ex: Tier 1 has six teams. You need to schedule for an 8 game season. Home-and-away round robin results in 10 games. Is the number of games in a season a fixed hard requirement? 

NUMBER of games first.

8. Do you have any data on games that had missing referees? Ex: No referee assigned, missing/unfilled referee slots, fields/clubs/locations/matches that are hard to fill?

No data. GotSport has a section for referee assignment. The league probably won’t know referee data since they don’t assign referees. Assignors coordinate with the clubs for consolidating games. Field scheduler is separate from match making. No real integration with match officials. 

League accepts certain black out dates for availability. Generally doesn’t care too much about *specific* scheduling, but if the club can provide field level availability. 

9. Does the league have a budget line for technical consultation and/or scheduler compensation? If you got a complete competition schedule (tiers and divisions automatically grouped, match ties, dates, fields automatically populated) ready for import into GotSport \~48 hours after registration closes for a season would the league pay a $1000 scheduler's fee?

Little budget at the moment. There might be a budget in the future since the league’s finances are growing.

Other notes:

If a team drops out, games are simply adjusted.

EDP Does NO customization schedule is done in less than a week due to simple schedules and divisions.

About half of the divisions Central League runs are customized. 