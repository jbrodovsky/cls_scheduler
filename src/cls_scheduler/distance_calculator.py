"""Distance calculation module for geocoding and distance matrix generation.

This module handles:
- Geocoding team addresses to lat/lon coordinates
- Computing pairwise distances between all teams
- Caching geocoding results to avoid API rate limits
- Saving distance matrix for debugging
"""

from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import time
import logging

from .models import Team

logger = logging.getLogger(__name__)

DEFAULT_COORDS = (40.05, -75.42) # Devon, PA (Central League HQ) as fallback


class DistanceCalculator:
    """Handles geocoding and distance calculations with caching."""

    def __init__(
        self,
        cache_file: str = "geocode_cache.json",
        user_agent: str = "cls_scheduler"
    ):
        """Initialize distance calculator.

        Args:
            cache_file: Path to JSON file for caching geocoded addresses
            user_agent: User agent string for Nominatim API
        """
        self.geolocator = Nominatim(user_agent=user_agent)
        self.cache_file = Path(cache_file)
        self.geocode_cache = self._load_cache()

    def _load_cache(self) -> Dict[str, Dict[str, float]]:
        """Load previously geocoded addresses from cache.

        Returns:
            Dictionary mapping address -> {lat, lon}
        """
        if self.cache_file.exists():
            try:
                with open(self.cache_file) as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}, starting fresh")
                return {}
        return {}

    def _save_cache(self) -> None:
        """Persist geocoding results to cache file."""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.geocode_cache, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save cache: {e}")

    def geocode_address(
        self,
        address: str,
        fallback_coords: Optional[Tuple[float, float]] = None
    ) -> Tuple[float, float]:
        """Get lat/lon for an address.

        Uses cache to avoid redundant API calls.
        Respects Nominatim rate limit (1 req/sec).

        Args:
            address: Address string to geocode
            fallback_coords: Coordinates to use if geocoding fails

        Returns:
            Tuple of (latitude, longitude)
        """
        if address in self.geocode_cache:
            cached = self.geocode_cache[address]
            return cached['lat'], cached['lon']

        time.sleep(1.1)

        try:
            location = self.geolocator.geocode(address, timeout=10)
            if location:
                coords = {
                    'lat': location.latitude,
                    'lon': location.longitude
                }
                self.geocode_cache[address] = coords
                self._save_cache()
                logger.info(f"Geocoded: {address} -> {coords}")
                return coords['lat'], coords['lon']
            else:
                logger.warning(f"Could not geocode: {address}, using fallback")
                if fallback_coords:
                    return fallback_coords
                return DEFAULT_COORDS

        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding error for {address}: {e}")
            if fallback_coords:
                return fallback_coords
            return DEFAULT_COORDS

    def geocode_team(
        self,
        team: Team,
        all_teams: Optional[List[Team]] = None
    ) -> Tuple[float, float]:
        """Get lat/lon for a team's location.

        Uses cache and has fallback strategy:
        1. Try geocoding the team's address
        2. If fails, try using another team's coords from same club
        3. If fails, use regional default

        Args:
            team: Team to geocode
            all_teams: All teams (for finding club fallbacks)

        Returns:
            Tuple of (latitude, longitude)
        """
        if team.latitude is not None and team.longitude is not None:
            return team.latitude, team.longitude

        fallback_coords = None
        if all_teams:
            for other in all_teams:
                if (other.club_name == team.club_name and
                    other.latitude is not None and
                    other.longitude is not None):
                    fallback_coords = (other.latitude, other.longitude)
                    logger.info(
                        f"Using {other.team_name} coords as fallback for {team.team_name}"
                    )
                    break

        return self.geocode_address(team.location, fallback_coords)

    def update_team_coordinates(
        self,
        teams: List[Team]
    ) -> List[Team]:
        """Geocode all teams and return new Team objects with coordinates.

        Args:
            teams: List of teams to geocode

        Returns:
            List of new Team objects with latitude/longitude populated
        """
        updated_teams = []

        for team in teams:
            lat, lon = self.geocode_team(team, teams)

            updated_team = Team(
                team_id=team.team_id,
                team_name=team.team_name,
                club_name=team.club_name,
                location=team.location,
                gender=team.gender,
                age=team.age,
                tier=team.tier,
                division_subgroup=team.division_subgroup,
                latitude=lat,
                longitude=lon,
                seed=team.seed
            )
            updated_teams.append(updated_team)

        return updated_teams

    def build_distance_matrix(
        self,
        teams: List[Team],
        output_file: Optional[str] = "distance_matrix.json"
    ) -> Dict[Tuple[str, str], float]:
        """Precompute all pairwise distances.

        Args:
            teams: List of teams (must have lat/lon populated)
            output_file: Optional path to save distance matrix JSON

        Returns:
            Dictionary mapping (team_id_1, team_id_2) -> distance_miles
        """
        matrix: Dict[Tuple[str, str], float] = {}

        team_coords: Dict[str, Tuple[float, float]] = {}
        for team in teams:
            if team.latitude is None or team.longitude is None:
                raise ValueError(
                    f"Team {team.team_name} missing coordinates. "
                    f"Run update_team_coordinates() first."
                )
            team_coords[team.team_id] = (team.latitude, team.longitude)

        logger.info(f"Computing distance matrix for {len(teams)} teams...")

        for i, team_a in enumerate(teams):
            for team_b in teams[i:]:
                if team_a.team_id == team_b.team_id:
                    distance = 0.0
                else:
                    coords_a = team_coords[team_a.team_id]
                    coords_b = team_coords[team_b.team_id]
                    distance = geodesic(coords_a, coords_b).miles

                matrix[(team_a.team_id, team_b.team_id)] = distance
                matrix[(team_b.team_id, team_a.team_id)] = distance

        logger.info(f"Distance matrix built with {len(matrix)} entries")

        if output_file:
            self._save_distance_matrix(matrix, teams, output_file)

        return matrix

    def _save_distance_matrix(
        self,
        matrix: Dict[Tuple[str, str], float],
        teams: List[Team],
        output_file: str
    ) -> None:
        """Save distance matrix as JSON for inspection/debugging.

        Args:
            matrix: Distance matrix
            teams: List of teams
            output_file: Path to save JSON
        """
        serializable = {
            f"{k[0]}|{k[1]}": round(v, 2) for k, v in matrix.items()
        }

        team_info = {
            team.team_id: {
                'name': team.team_name,
                'club': team.club_name,
                'location': team.location,
                'coords': [team.latitude, team.longitude]
            }
            for team in teams
        }

        output = {
            'teams': team_info,
            'distances': serializable,
            'num_teams': len(teams),
            'num_distances': len(matrix)
        }

        try:
            with open(output_file, 'w') as f:
                json.dump(output, f, indent=2)
            logger.info(f"Distance matrix saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save distance matrix: {e}")

    def get_distance(
        self,
        team1: Team,
        team2: Team,
        distance_matrix: Dict[Tuple[str, str], float]
    ) -> float:
        """Get distance between two teams from matrix.

        Args:
            team1: First team
            team2: Second team
            distance_matrix: Precomputed distance matrix

        Returns:
            Distance in miles
        """
        return distance_matrix.get((team1.team_id, team2.team_id), 0.0)


def compute_distances_for_teams(
    teams: List[Team],
    cache_file: str = "geocode_cache.json",
    output_file: str = "distance_matrix.json"
) -> Tuple[List[Team], Dict[Tuple[str, str], float]]:
    """Convenience function to geocode teams and build distance matrix.

    Args:
        teams: List of teams to process
        cache_file: Path to geocoding cache
        output_file: Path to save distance matrix

    Returns:
        Tuple of (geocoded_teams, distance_matrix)

    Example:
        teams, distances = compute_distances_for_teams(teams)
    """
    calculator = DistanceCalculator(cache_file=cache_file)

    logger.info("Geocoding teams...")
    geocoded_teams = calculator.update_team_coordinates(teams)

    logger.info("Building distance matrix...")
    distance_matrix = calculator.build_distance_matrix(
        geocoded_teams,
        output_file=output_file
    )

    return geocoded_teams, distance_matrix
