"""Core data models for the Central League Soccer Tie Pattern Generator.

This module defines the primary data structures used throughout the scheduler:
- Team: Immutable team representation
- Game: Represents a scheduled match
- TeamGameStats: Tracks game counts and opponent history
- Schedule: Complete schedule for a division
- MatchConstraints: Configuration for schedule generation
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List
from enum import Enum


class Gender(Enum):
    """Gender categories for team classification."""
    MALE = "m"
    FEMALE = "f"


class Season(Enum):
    """Season types with standard game counts."""
    FALL = "fall"
    WINTER = "winter"
    SPRING = "spring"

    def default_target_games(self) -> int:
        """Return standard game count for season."""
        return {
            Season.FALL: 8,
            Season.WINTER: 6,
            Season.SPRING: 5,
        }[self]


@dataclass
class Team:
    """Immutable team representation.

    Attributes:
        team_id: Unique identifier (e.g., "U12_TIER1_A_001")
        team_name: Display name (e.g., "Radnor Red")
        club_name: Parent club name (e.g., "Radnor SC")
        location: Address for geocoding
        gender: Male or Female
        age: Age group as integer (e.g., 8, 12, 19)
        tier: Competitive tier (1=highest, 6=lowest)
        division_subgroup: Bracket identifier (e.g., "A", "White", "Blue")
        latitude: Geocoded latitude (None if not yet geocoded)
        longitude: Geocoded longitude (None if not yet geocoded)
        seed: Bracket seeding position (e.g., "A1", "B2")
    """
    team_id: str
    team_name: str
    club_name: str
    location: str
    gender: Gender
    age: int
    tier: int
    division_subgroup: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    seed: Optional[str] = None

    def __hash__(self) -> int:
        """Hash by team_id for use in sets/dicts."""
        return hash(self.team_id)

    def same_club(self, other: 'Team') -> bool:
        """Check if two teams are from the same club.

        Args:
            other: Another team to compare

        Returns:
            True if both teams have the same club_name
        """
        return self.club_name == other.club_name

    def can_play(self, other: 'Team', allow_club_conflicts: bool = False) -> bool:
        """Check if this team can play against another team.

        Args:
            other: Opponent team
            allow_club_conflicts: If False, same-club teams cannot play

        Returns:
            True if matchup is valid
        """
        if self.team_id == other.team_id:
            return False

        if not allow_club_conflicts and self.same_club(other):
            return False

        return True


@dataclass
class Game:
    """Represents a scheduled match.

    Attributes:
        game_id: Unique identifier for the game
        home_team: Team playing at home
        away_team: Team playing away
        round_num: Round/week number (1-based)
        distance_miles: Travel distance from away team to home team
        has_conflict: True if this is a forced club conflict
    """
    game_id: str
    home_team: Team
    away_team: Team
    round_num: int
    distance_miles: float = 0.0
    has_conflict: bool = False

    def reverse(self) -> 'Game':
        """Return the same matchup with home/away swapped.

        Returns:
            New Game with home and away teams reversed
        """
        return Game(
            game_id=f"{self.game_id}_rev",
            home_team=self.away_team,
            away_team=self.home_team,
            round_num=self.round_num,
            distance_miles=self.distance_miles,
            has_conflict=self.has_conflict
        )

    def involves_team(self, team: Team) -> bool:
        """Check if a team is playing in this game.

        Args:
            team: Team to check

        Returns:
            True if team is either home or away
        """
        return self.home_team == team or self.away_team == team

    def get_opponent(self, team: Team) -> Optional[Team]:
        """Get the opponent for a given team in this game.

        Args:
            team: Team to find opponent for

        Returns:
            Opponent team, or None if team is not in this game
        """
        if self.home_team == team:
            return self.away_team
        elif self.away_team == team:
            return self.home_team
        return None

    def is_home_game_for(self, team: Team) -> bool:
        """Check if this is a home game for the given team.

        Args:
            team: Team to check

        Returns:
            True if team is home team
        """
        return self.home_team == team


@dataclass
class TeamGameStats:
    """Track game counts for constraint validation.

    Attributes:
        team: Team these stats belong to
        total_games: Total number of games assigned
        home_games: Number of home games
        away_games: Number of away games
        opponents: Mapping of opponent -> number of times played
    """
    team: Team
    total_games: int = 0
    home_games: int = 0
    away_games: int = 0
    opponents: Dict[Team, int] = field(default_factory=dict)

    def remaining_games(self, target: int) -> int:
        """Calculate how many more games needed to reach target.

        Returns:
            Number of games still needed (may be negative if over-scheduled)
        """
        return target - self.total_games

    @property
    def home_away_balance(self) -> float:
        """Return ratio of home games (ideal = 0.5).

        Returns:
            Proportion of home games (0.0 to 1.0)
        """
        if self.total_games == 0:
            return 0.5
        return self.home_games / self.total_games

    def add_game(self, game: Game) -> None:
        """Record a game assignment.

        Args:
            game: Game to add to stats
        """
        opponent = game.get_opponent(self.team)
        if opponent is None:
            return

        self.total_games += 1

        if game.is_home_game_for(self.team):
            self.home_games += 1
        else:
            self.away_games += 1

        self.opponents[opponent] = self.opponents.get(opponent, 0) + 1

    def times_played(self, opponent: Team) -> int:
        """Get number of times played against a specific opponent.

        Args:
            opponent: Team to check

        Returns:
            Number of games against opponent
        """
        return self.opponents.get(opponent, 0)


@dataclass
class MatchConstraints:
    """Configuration for schedule generation.

    Attributes:
        season: Season type (affects default target games)
        target_games: Number of games each team should play
        allow_club_conflicts: If True, same-club teams can play each other
        max_repeat_opponents: Maximum times a team can play same opponent
        tier_crossover_rules: Mapping of tier -> list of allowed opponent tiers
                             Example: {1: [1, 2], 2: [1, 2, 3]}
    """
    season: Season
    target_games: Optional[int] = None
    allow_club_conflicts: bool = False
    max_repeat_opponents: int = 2
    tier_crossover_rules: Dict[int, List[int]] = field(default_factory=dict)

    def __post_init__(self):
        """Set default target_games from season if not provided."""
        if self.target_games is None:
            self.target_games = self.season.default_target_games()

    def can_crossover(self, tier1: int, tier2: int) -> bool:
        """Check if teams from two tiers can play each other.

        Args:
            tier1: First tier
            tier2: Second tier

        Returns:
            True if crossover is allowed
        """
        if tier1 == tier2:
            return True

        if tier1 in self.tier_crossover_rules:
            return tier2 in self.tier_crossover_rules[tier1]

        if tier2 in self.tier_crossover_rules:
            return tier1 in self.tier_crossover_rules[tier2]

        return True


@dataclass
class Schedule:
    """Complete schedule for a division.

    Attributes:
        division_name: Name/identifier for this division
        teams: All teams in the division
        games: All scheduled games
        distance_matrix: Precomputed distances between teams
        stats: Game statistics for each team
    """
    division_name: str
    teams: List[Team]
    target_games: int
    games: List[Game] = field(default_factory=list)
    distance_matrix: Dict[tuple[str, str], float] = field(default_factory=dict)
    stats: Dict[Team, TeamGameStats] = field(default_factory=dict)

    def __post_init__(self):
        """Initialize stats for all teams if not provided."""
        if not self.stats:
            self.stats = {team: TeamGameStats(team) for team in self.teams}

    def add_game(self, game: Game) -> None:
        """Add a game to the schedule and update stats.

        Args:
            game: Game to add
        """
        self.games.append(game)
        self.stats[game.home_team].add_game(game)
        self.stats[game.away_team].add_game(game)

    def get_games_for_team(self, team: Team) -> List[Game]:
        """Get all games involving a specific team.

        Args:
            team: Team to find games for

        Returns:
            List of games where team is home or away
        """
        return [g for g in self.games if g.involves_team(team)]

    def validate(self) -> List[str]:
        """Validate schedule against constraints.

        Returns:
            List of constraint violation messages (empty if valid)
        """
        violations = []

        for team in self.teams:
            stats = self.stats[team]

            if stats.total_games != self.target_games:
                remaining = stats.remaining_games(self.target_games)
                violations.append(
                    f"{team.team_name}: has {stats.total_games} games, "
                    f"expected {self.target_games} (delta: {remaining})"
                )

            for opponent, count in stats.opponents.items():
                if team.same_club(opponent):
                    violations.append(
                        f"{team.team_name} plays {opponent.team_name} "
                        f"({count}x) - CLUB CONFLICT"
                    )

        for game in self.games:
            if game.home_team == game.away_team:
                violations.append(
                    f"Game {game.game_id}: Team cannot play itself"
                )

        return violations

    def get_average_travel_distance(self, team: Team) -> float:
        """Calculate average travel distance for a team.

        Args:
            team: Team to calculate for

        Returns:
            Average distance in miles (0.0 if no away games)
        """
        team_games = self.get_games_for_team(team)
        away_games = [g for g in team_games if g.away_team == team]

        if not away_games:
            return 0.0

        total_distance = sum(g.distance_miles for g in away_games)
        return total_distance / len(away_games)
