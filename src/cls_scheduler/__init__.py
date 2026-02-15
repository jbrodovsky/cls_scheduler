__version__ = "0.1.0"


from .cli import main as cli_main
from .models import Team, Game, Schedule, MatchConstraints, Season, Gender, TeamGameStats
from .data_loader import load_teams_from_csv, assign_bracket_seeds, to_table, from_table
# from .team_grouper import TeamGroup, TeamGrouper, group_teams_for_season

__all__ = [
    # Core models
    "Team",
    "Game",
    "Schedule",
    "MatchConstraints",
    "TeamGameStats",
    "Season",
    "Gender",
    # Data loading
    "load_teams_from_csv",
    "assign_bracket_seeds",
    "to_table",
    "from_table",
    # Team grouping
    "TeamGroup",
    "TeamGrouper",
    "group_teams_for_season",
]

def main():
    """CLI entry point."""
    return cli_main()