"""Team grouping module for creating optimal round-robin divisions.

This module groups teams by gender, age, tier, and then subdivides by geographic
distance to create balanced groups suitable for round-robin scheduling.

Grouping Rules:
- 1-9 teams: Keep in 1 group
- 10-14 teams: Split into 2 groups (evenly distributed)
- 15+ teams: Split into 3+ groups

The goal is to prefer larger groups that can run complete round-robin schedules
rather than undersized groups that require crossover games.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from collections import defaultdict
import logging

from sklearn.cluster import KMeans
import numpy as np

from .models import Team, Season

logger = logging.getLogger(__name__)


@dataclass
class TeamGroup:
    """A group of teams that will play together.

    Attributes:
        group_id: Unique identifier (e.g., "U12_M_TIER1_A")
        teams: Teams in this group
        gender: Gender for all teams in group
        age: Age for all teams in group
        tier: Tier for all teams in group
        division_label: Subdivision label (A, B, C, etc.)
    """
    group_id: str
    teams: List[Team]
    gender: str
    age: int
    tier: int
    division_label: str

    @property
    def size(self) -> int:
        """Number of teams in group."""
        return len(self.teams)

    @property
    def has_locations(self) -> bool:
        """Check if all teams have geocoded locations."""
        return all(t.latitude is not None and t.longitude is not None
                  for t in self.teams)

    def get_center_point(self) -> Tuple[float, float]:
        """Calculate geographic center of group.

        Returns:
            Tuple of (latitude, longitude) or (0, 0) if no locations
        """
        if not self.has_locations:
            return (0.0, 0.0)

        lats = [t.latitude for t in self.teams if t.latitude is not None]
        lons = [t.longitude for t in self.teams if t.longitude is not None]

        return (sum(lats) / len(lats), sum(lons) / len(lons))


class TeamGrouper:
    """Creates optimal team groupings for round-robin scheduling."""

    def __init__(self, season: Season):
        """Initialize grouper.

        Args:
            season: Season type (affects target game count)
        """
        self.season = season
        self.target_games = season.default_target_games()

    def group_teams(self, teams: List[Team]) -> List[TeamGroup]:
        """Group teams by gender/age/tier, then subdivide by distance.

        Args:
            teams: All teams to group

        Returns:
            List of TeamGroup objects
        """
        # Step 1: Group by gender, age, tier
        primary_groups = self._group_by_demographics(teams)

        # Step 2: Within each primary group, subdivide by distance
        final_groups = []
        for key, team_list in primary_groups.items():
            gender, age, tier = key
            subgroups = self._subdivide_by_distance(team_list, gender, age, tier)
            final_groups.extend(subgroups)

        logger.info(f"Created {len(final_groups)} team groups from {len(teams)} teams")
        return final_groups

    def _group_by_demographics(
        self,
        teams: List[Team]
    ) -> Dict[Tuple[str, int, int], List[Team]]:
        """Group teams by gender, age, and tier.

        Args:
            teams: Teams to group

        Returns:
            Dictionary mapping (gender, age, tier) -> list of teams
        """
        groups = defaultdict(list)

        for team in teams:
            key = (team.gender.value, team.age, team.tier)
            groups[key].append(team)

        return dict(groups)

    def _subdivide_by_distance(
        self,
        teams: List[Team],
        gender: str,
        age: int,
        tier: int
    ) -> List[TeamGroup]:
        """Subdivide a demographic group by geographic distance.

        Args:
            teams: Teams in the demographic group
            gender: Gender value
            age: Age value
            tier: Tier value

        Returns:
            List of TeamGroup objects
        """
        n_teams = len(teams)

        # Determine number of subdivisions based on team count
        n_groups = self._calculate_num_groups(n_teams)

        if n_groups == 1:
            # Single group - no subdivision needed
            group_id = f"U{age}_{gender.upper()}_TIER{tier}_A"
            return [TeamGroup(
                group_id=group_id,
                teams=teams,
                gender=gender,
                age=age,
                tier=tier,
                division_label="A"
            )]

        # Multiple groups - cluster by distance
        return self._cluster_by_location(teams, n_groups, gender, age, tier)

    def _calculate_num_groups(self, n_teams: int) -> int:
        """Determine optimal number of groups based on team count.

        Rules:
        - 1-9 teams: 1 group
        - 10-14 teams: 2 groups
        - 15-19 teams: 3 groups
        - 20-24 teams: 4 groups
        - etc. (add group every 5 teams after 15)

        Args:
            n_teams: Number of teams

        Returns:
            Number of groups to create
        """
        if n_teams <= 9:
            return 1
        elif n_teams <= 14:
            return 2
        else:
            # For 15+, create groups of approximately 5-7 teams each
            # Use ceiling division to prefer slightly larger groups
            return (n_teams + 4) // 5  # This gives us groups of ~5

    def _cluster_by_location(
        self,
        teams: List[Team],
        n_groups: int,
        gender: str,
        age: int,
        tier: int
    ) -> List[TeamGroup]:
        """Cluster teams by geographic location using K-means.

        Args:
            teams: Teams to cluster
            n_groups: Number of clusters to create
            gender: Gender value
            age: Age value
            tier: Tier value

        Returns:
            List of TeamGroup objects
        """
        # Extract coordinates for teams with locations
        coords = []
        teams_with_coords = []
        teams_without_coords = []

        for team in teams:
            if team.latitude is not None and team.longitude is not None:
                coords.append([team.latitude, team.longitude])
                teams_with_coords.append(team)
            else:
                teams_without_coords.append(team)

        if len(coords) < n_groups:
            # Not enough geocoded teams for clustering - fall back to simple division
            logger.warning(
                f"Only {len(coords)}/{len(teams)} teams have locations. "
                "Falling back to simple division."
            )
            return self._simple_division(teams, n_groups, gender, age, tier)

        # Perform K-means clustering
        kmeans = KMeans(n_clusters=n_groups, random_state=42, n_init=10)
        labels = kmeans.fit_predict(coords)

        # Organize teams by cluster
        clusters = [[] for _ in range(n_groups)]
        for team, label in zip(teams_with_coords, labels):
            clusters[label].append(team)

        # Distribute teams without coordinates evenly across clusters
        for i, team in enumerate(teams_without_coords):
            smallest_cluster = min(range(n_groups), key=lambda idx: len(clusters[idx]))
            clusters[smallest_cluster].append(team)

        # Create TeamGroup objects
        division_labels = self._generate_division_labels(n_groups)
        groups = []

        for i, (cluster_teams, label) in enumerate(zip(clusters, division_labels)):
            if not cluster_teams:
                continue

            group_id = f"U{age}_{gender.upper()}_TIER{tier}_{label}"
            groups.append(TeamGroup(
                group_id=group_id,
                teams=cluster_teams,
                gender=gender,
                age=age,
                tier=tier,
                division_label=label
            ))

        return groups

    def _simple_division(
        self,
        teams: List[Team],
        n_groups: int,
        gender: str,
        age: int,
        tier: int
    ) -> List[TeamGroup]:
        """Divide teams evenly without clustering (fallback method).

        Args:
            teams: Teams to divide
            n_groups: Number of groups
            gender: Gender value
            age: Age value
            tier: Tier value

        Returns:
            List of TeamGroup objects
        """
        # Sort teams by name for consistent grouping
        sorted_teams = sorted(teams, key=lambda t: t.team_name)

        # Calculate teams per group
        teams_per_group = len(sorted_teams) // n_groups
        remainder = len(sorted_teams) % n_groups

        division_labels = self._generate_division_labels(n_groups)
        groups = []
        start_idx = 0

        for i, label in enumerate(division_labels):
            # Give extra team to first 'remainder' groups
            group_size = teams_per_group + (1 if i < remainder else 0)
            group_teams = sorted_teams[start_idx:start_idx + group_size]

            group_id = f"U{age}_{gender.upper()}_TIER{tier}_{label}"
            groups.append(TeamGroup(
                group_id=group_id,
                teams=group_teams,
                gender=gender,
                age=age,
                tier=tier,
                division_label=label
            ))

            start_idx += group_size

        return groups

    def _generate_division_labels(self, n_groups: int) -> List[str]:
        """Generate division labels (A, B, C, ... Z, AA, AB, ...).

        Args:
            n_groups: Number of labels to generate

        Returns:
            List of label strings
        """
        labels = []
        for i in range(n_groups):
            if i < 26:
                labels.append(chr(65 + i))  # A-Z
            else:
                # AA, AB, AC, etc.
                first = chr(65 + (i // 26) - 1)
                second = chr(65 + (i % 26))
                labels.append(f"{first}{second}")
        return labels


def group_teams_for_season(
    teams: List[Team],
    season: Season
) -> List[TeamGroup]:
    """Convenience function to group teams for a season.

    Args:
        teams: All teams to group
        season: Season type

    Returns:
        List of TeamGroup objects

    Example:
        from cls_scheduler import load_teams_from_csv, Season

        teams = load_teams_from_csv("teams.csv")
        groups = group_teams_for_season(teams, Season.FALL)

        for group in groups:
            print(f"{group.group_id}: {group.size} teams")
    """
    grouper = TeamGrouper(season)
    return grouper.group_teams(teams)
