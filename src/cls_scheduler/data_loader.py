"""Data loading module for parsing team CSV files.

This module handles reading CSV files and converting them into Team objects.
Supports the cleaned-data.csv format with columns:
- Club Name, Team Name, Location, Gender, Age, Preferred Division
"""

from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict
import logging

from .models import Team, Gender

logger = logging.getLogger(__name__)

# 1. Setup the Geocoder (User Agent is required by OSM policy)
geolocator = Nominatim(user_agent="central_league_scheduler_v1")

# Wrapper to respect the 1-second rate limit automatically
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)

class DataLoader:
    """Loads and parses team data from CSV files."""


    def __init__(self, csv_path: str):
        """Initialize data loader.

        Args:
            csv_path: Path to CSV file containing team data
        """
        self.csv_path = Path(csv_path)
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

    def load_teams(
        self,
        filter_gender: Optional[str] = None,
        filter_age: Optional[str] = None,
        filter_tier: Optional[int] = None
    ) -> List[Team]:
        """Load teams from CSV file.

        Args:
            filter_gender: Only load teams of this gender (e.g., "m" or "f")
            filter_age: Only load teams of this age group (e.g., "U12")
            filter_tier: Only load teams of this tier (e.g., 1, 2, 3)

        Returns:
            List of Team objects

        Raises:
            ValueError: If CSV format is invalid or required columns are missing
        """
        try:
            df = pd.read_csv(self.csv_path)
        except Exception as e:
            raise ValueError(f"Failed to read CSV: {e}")

        required_columns = {
            'Club Name', 'Team Name', 'Location', 'Gender', 'Age', 'Preferred Division'
        }
        missing = required_columns - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        df = df.dropna(subset=['Club Name', 'Team Name'])

        if filter_gender:
            df = df[df['Gender'].str.lower() == filter_gender.lower()]

        if filter_age:
            # Parse filter_age if it's in "U12" format
            filter_age_str = filter_age.strip().upper()
            if filter_age_str.startswith('U'):
                filter_age_str = filter_age_str[1:]
            # Filter by comparing string representations since CSV has "U12" format
            df = df[df['Age'].str.strip().str.upper().str.replace('U', '') == filter_age_str]

        if filter_tier is not None:
            df = df[df['Preferred Division'].apply(
                lambda x: self._extract_tier(x) == filter_tier
            )]

        teams = []
        for idx, row in df.iterrows():
            try:
                team = self._row_to_team(row, idx)
                teams.append(team)
            except Exception as e:
                logger.warning(f"Skipping row {idx}: {e}")
                continue

        logger.info(f"Loaded {len(teams)} teams from {self.csv_path}")
        return teams

    def _row_to_team(self, row: pd.Series, idx: int) -> Team:
        """Convert a CSV row to a Team object.

        Args:
            row: Pandas Series representing a row
            idx: Row index for generating team_id

        Returns:
            Team object

        Raises:
            ValueError: If row data is invalid
        """
        club_name = str(row['Club Name']).strip()
        team_name = str(row['Team Name']).strip()
        location = str(row['Location']).strip()

        # Geocoding disabled for performance - set lat/lon to None
        lat, lon = None, None
        
        gender_str = str(row['Gender']).strip().lower()
        if gender_str == 'm':
            gender = Gender.MALE
        elif gender_str == 'f':
            gender = Gender.FEMALE
        else:
            raise ValueError(f"Invalid gender: {gender_str}")

        age_str = str(row['Age']).strip()
        age = self._parse_age(age_str)

        preferred_division = str(row['Preferred Division']).strip()
        tier = self._extract_tier(preferred_division)
        
        #division_subgroup = self._extract_division_subgroup(preferred_division)

        team_id = f"U{age}_{gender.value.upper()}_TIER{tier}_{idx:03d}"

        return Team(
            team_id=team_id,
            team_name=team_name,
            club_name=club_name,
            location=location,
            latitude=lat,
            longitude=lon,
            gender=gender,
            age=age,
            tier=tier,
            division_subgroup=None
        )

    def _parse_age(self, age_str: str) -> int:
        """Parse age string to integer.

        Args:
            age_str: Age string like "U12", "U9", or just "12"

        Returns:
            Age as integer (e.g., 12, 9)

        Raises:
            ValueError: If age format is invalid
        """
        age_str = age_str.strip().upper()
        if age_str.startswith('U'):
            age_str = age_str[1:]
        try:
            return int(age_str)
        except ValueError:
            raise ValueError(f"Invalid age format: {age_str}")

    def _extract_tier(self, preferred_division: str) -> int:
        """Extract tier number from Preferred Division string.

        Args:
            preferred_division: String like "Tier 1", "Tier 2", "Competitive", etc.

        Returns:
            Tier number (1-6)
        """
        division_lower = preferred_division.lower()

        if 'tier 1' in division_lower or division_lower == 'tier 1':
            return 1
        elif 'tier 2' in division_lower or division_lower == 'tier 2':
            return 2
        elif 'tier 3' in division_lower or division_lower == 'tier 3':
            return 3
        elif 'tier 4' in division_lower or division_lower == 'tier 4':
            return 4
        elif 'tier 5' in division_lower or division_lower == 'tier 5':
            return 5
        elif 'tier 6' in division_lower or division_lower == 'tier 6':
            return 6
        elif 'competitive' in division_lower:
            return 1
        elif 'developmental' in division_lower:
            return 2
        else:
            logger.warning(f"Unknown division: {preferred_division}, defaulting to Tier 3")
            return 3

    def _extract_division_subgroup(self, preferred_division: str) -> str:
        """Extract division subgroup/bracket identifier.

        For simple tier labels, returns "A".
        For complex labels like "Tier 3 White", returns "White".

        Args:
            preferred_division: String like "Tier 1", "Tier 3 White", etc.

        Returns:
            Division subgroup identifier
        """
        parts = preferred_division.strip().split()

        if len(parts) <= 2:
            return "A"

        return parts[-1]


def load_teams_from_csv(
    csv_path: str,
    **filters
) -> List[Team]:
    """Convenience function to load teams from CSV.

    Args:
        csv_path: Path to CSV file
        **filters: Optional filters (gender, age, tier)

    Returns:
        List of Team objects

    Example:
        teams = load_teams_from_csv(
            "teams.csv",
            gender="m",
            age="U12"
        )
    """
    loader = DataLoader(csv_path)
    return loader.load_teams(**filters)


def assign_bracket_seeds(
    teams: List[Team],
    seed_by: str = "team_name"
) -> List[Team]:
    """Assign bracket seeds to teams (A1, A2, B1, B2, etc.).

    Teams are grouped by division_subgroup, then sorted within each group,
    and assigned sequential seeds.

    Args:
        teams: List of teams to seed
        seed_by: Field to sort by ("team_name", "club_name", etc.)

    Returns:
        List of teams with seed attribute populated (as new Team objects)
    """
    from copy import copy

    teams_by_bracket: Dict[str, List[Team]] = {}
    for team in teams:
        bracket = team.division_subgroup
        if bracket not in teams_by_bracket:
            teams_by_bracket[bracket] = []
        teams_by_bracket[bracket].append(team)

    seeded_teams = []

    for bracket in sorted(teams_by_bracket.keys()):
        bracket_teams = teams_by_bracket[bracket]

        bracket_teams.sort(key=lambda t: getattr(t, seed_by))

        for i, team in enumerate(bracket_teams, start=1):
            seeded_team = Team(
                team_id=team.team_id,
                team_name=team.team_name,
                club_name=team.club_name,
                location=team.location,
                gender=team.gender,
                age=team.age,
                tier=team.tier,
                division_subgroup=team.division_subgroup,
                latitude=team.latitude,
                longitude=team.longitude,
                seed=f"{bracket}{i}"
            )
            seeded_teams.append(seeded_team)

    return seeded_teams


def to_table(teams: List[Team]) -> pd.DataFrame:
    """Convert a list of Team objects to a pandas DataFrame.

    Args:
        teams: List of Team objects to convert

    Returns:
        DataFrame with columns for all Team attributes

    Example:
        df = to_table(teams)
        print(df[['team_name', 'club_name', 'tier']])
    """
    if not teams:
        return pd.DataFrame()

    data = []
    for team in teams:
        data.append({
            'team_id': team.team_id,
            'team_name': team.team_name,
            'club_name': team.club_name,
            'location': team.location,
            'gender': team.gender.value if team.gender else None,
            'age': team.age,
            'tier': team.tier,
            'division_subgroup': team.division_subgroup,
            'latitude': team.latitude,
            'longitude': team.longitude,
            'seed': team.seed,
        })

    return pd.DataFrame(data)


def from_table(df: pd.DataFrame) -> List[Team]:
    """Convert a pandas DataFrame to a list of Team objects.

    Args:
        df: DataFrame with team data (from to_table or CSV)

    Returns:
        List of Team objects

    Example:
        df = pd.read_csv('teams.csv')
        teams = from_table(df)
    """
    if df.empty:
        return []

    teams = []
    for _, row in df.iterrows():
        # Parse gender
        gender_val = row.get('gender')
        if pd.notna(gender_val):
            gender_str = str(gender_val).strip().lower()
            gender = Gender.MALE if gender_str == 'm' else Gender.FEMALE
        else:
            gender = Gender.MALE  # Default

        team = Team(
            team_id=str(row['team_id']) if pd.notna(row.get('team_id')) else '',
            team_name=str(row['team_name']) if pd.notna(row.get('team_name')) else '',
            club_name=str(row['club_name']) if pd.notna(row.get('club_name')) else '',
            location=str(row['location']) if pd.notna(row.get('location')) else '',
            gender=gender,
            age=int(row['age']) if pd.notna(row.get('age')) else 0,
            tier=int(row['tier']) if pd.notna(row.get('tier')) else 1,
            division_subgroup=str(row['division_subgroup']) if pd.notna(row.get('division_subgroup')) else None,
            latitude=float(row['latitude']) if pd.notna(row.get('latitude')) else None,
            longitude=float(row['longitude']) if pd.notna(row.get('longitude')) else None,
            seed=str(row['seed']) if pd.notna(row.get('seed')) else None,
        )
        teams.append(team)

    return teams

