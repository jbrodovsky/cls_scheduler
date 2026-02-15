"""Command-line interface for CLS Scheduler."""

import argparse
import logging
from pathlib import Path
from typing import List

import pandas as pd

from .data_loader import load_teams_from_csv, to_table
from .models import Season, Team

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False):
    """Configure logging for CLI."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def group_and_export_teams(
    teams: List[Team],
    output_dir: Path,
    season: Season
) -> None:
    """Group teams by gender/age/tier and export to separate CSV files.

    Two-pass approach:
    1. First pass: Group by gender/age/tier, merge small tiers, write to disk
    2. Second pass: Merge small age groups (< 3 teams)

    Args:
        teams: List of teams to group
        output_dir: Directory to write CSV files
        season: Season for target game count context
    """
    import shutil

    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = output_dir / "temp"
    temp_dir.mkdir(exist_ok=True)

    # Convert teams to DataFrame
    teams_table = to_table(teams)

    # PASS 1: Group by gender/age/tier and merge small tiers
    genders = subdivide_division(teams_table, "gender")

    for gender_key, gender_df in genders.items():
        ages = subdivide_division(gender_df, "age")

        for age_key, age_df in ages.items():
            tiers = subdivide_division(age_df, "tier")
            merged_tiers = merge_subdivisions(tiers, 3)

            for tier_key, division_df in merged_tiers.items():
                filename = f"{gender_key}_{age_key}_{tier_key}_division.csv"
                filepath = temp_dir / filename
                division_df.to_csv(filepath, index=False)

    # PASS 2: Merge ages with < 3 teams total into adjacent ages
    division_count = 0
    for gender in ['m', 'f']:
        # Get all files for this gender
        gender_files = list(temp_dir.glob(f"{gender}_*_division.csv"))

        # Group divisions by age
        age_divisions = {}  # {age: [df1, df2, ...]}

        for filepath in gender_files:
            parts = filepath.stem.split('_')
            age = int(parts[1])
            df = pd.read_csv(filepath)

            if age not in age_divisions:
                age_divisions[age] = []
            age_divisions[age].append(df)

        # Calculate totals and merge ages with < 3 teams
        ages_sorted = sorted(age_divisions.keys())
        age_combined = {}  # {age: combined_df}

        for age in ages_sorted:
            age_combined[age] = pd.concat(age_divisions[age])

        # Merge ages with < 3 teams total
        merged_ages = merge_subdivisions(age_combined, 3)

        # For each merged age group, check if it was actually merged (multiple ages)
        # or kept separate (single age with >= 3 teams)
        for age_key, division_df in merged_ages.items():
            ages_in_div = sorted(division_df['age'].unique())

            if len(ages_in_div) > 1 or len(division_df) < sum(len(df) for df in age_divisions[age_key]):
                # This was merged across ages OR combined from multiple tier divisions
                # Write as one division
                tiers = sorted(division_df['tier'].unique())
                oldest_age = ages_in_div[-1]
                highest_skill_tier = tiers[0]

                filepath = output_dir / f"{gender}_{oldest_age}_{highest_skill_tier}_division.csv"
                division_df.to_csv(filepath, index=False)
                division_count += 1

                logger.info(
                    f"Exported {len(division_df)} teams to {gender}_{oldest_age}_{highest_skill_tier}_division.csv "
                    f"(Gender: {gender}, Ages: {ages_in_div}, Tiers: {tiers})"
                )
            else:
                # This age wasn't merged, write each tier division separately
                for df in age_divisions[age_key]:
                    tiers = sorted(df['tier'].unique())
                    tier = tiers[0]

                    filepath = output_dir / f"{gender}_{age_key}_{tier}_division.csv"
                    df.to_csv(filepath, index=False)
                    division_count += 1

                    logger.info(
                        f"Exported {len(df)} teams to {gender}_{age_key}_{tier}_division.csv "
                        f"(Gender: {gender}, Ages: [np.int64({age_key})], Tiers: {tiers})"
                    )

    # Clean up temp directory
    shutil.rmtree(temp_dir)

    logger.info(f"Created {division_count} division files in {output_dir}")
    

def subdivide_division(division: pd.DataFrame, criteria: str) -> dict:
    """
    Subdivide a division into subdivisions based on the next sorting criteria.
    Always returns a dict, even for small divisions.
    """
    subdivisions = {}
    # Go through and subdivide the division based on the next sorting criteria
    for value in division[criteria].unique():
        subdivisions[value] = division.loc[division[criteria] == value]

    return subdivisions

def merge_subdivisions(data_dict, min_length):
    # 1. Sort keys to ensure we merge adjacent items (1 with 2, not 1 with 5)
    sorted_keys = sorted(data_dict.keys())
    
    new_dict = {}
    buffer_frames = []
    buffer_keys = []
    current_buffer_len = 0
    
    for key in sorted_keys:
        df = data_dict[key]
        
        # Add to buffer
        buffer_frames.append(df)
        buffer_keys.append(key)
        current_buffer_len += len(df)
        
        # 2. Check if we reached the threshold
        if current_buffer_len >= min_length:
            # Create a combined key (e.g., the first key of the group)
            new_key = buffer_keys[0] 
            
            # Merge and store
            new_dict[new_key] = pd.concat(buffer_frames)
            
            # Reset buffer
            buffer_frames = []
            buffer_keys = []
            current_buffer_len = 0
            
    # 3. Handle the "Tail" (Leftovers)
    # If the loop finishes and we still have data in the buffer (it was < min_len),
    # we must merge it into the PREVIOUS valid entry.
    if buffer_frames:
        if new_dict:
            # Get the last key we successfully added
            last_key = list(new_dict.keys())[-1]
            
            # Combine the last successful entry with the leftover buffer
            leftover_df = pd.concat(buffer_frames)
            new_dict[last_key] = pd.concat([new_dict[last_key], leftover_df])
        else:
            # Edge case: All data combined is still smaller than min_length
            # Just return what we have as a single entry
            new_key = buffer_keys[0]
            new_dict[new_key] = pd.concat(buffer_frames)
            
    return new_dict


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='CLS Scheduler - Generate match schedules for Central League Soccer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process teams and group by gender/age/tier
  cls-scheduler group tests/fixtures/scenario_0_teams.csv --season fall --output output/

  # Verbose output
  cls-scheduler group teams.csv --season winter --output grouped/ --verbose
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Group command
    group_parser = subparsers.add_parser(
        'group',
        help='Load teams CSV and split into groups by gender/age/tier'
    )
    group_parser.add_argument(
        'input_csv',
        type=Path,
        help='Path to input teams CSV file'
    )
    group_parser.add_argument(
        '--season',
        type=str,
        required=True,
        choices=['fall', 'winter', 'spring'],
        help='Season for scheduling (determines target game count)'
    )
    group_parser.add_argument(
        '--output',
        type=Path,
        default=Path('output'),
        help='Output directory for grouped CSV files (default: output/)'
    )
    group_parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    setup_logging(args.verbose)
    
    if args.command == 'group':
        logger.info(f"Loading teams from {args.input_csv}")
        
        if not args.input_csv.exists():
            logger.error(f"Input file not found: {args.input_csv}")
            return 1
        
        try:
            # Parse season
            season = Season(args.season.lower())
            
            # Load teams
            teams = load_teams_from_csv(str(args.input_csv))
            logger.info(f"Loaded {len(teams)} teams")
            
            # Group and export
            group_and_export_teams(teams, args.output, season)
            logger.info(f"Successfully grouped teams into {args.output}")
            
        except Exception as e:
            logger.error(f"Failed to process teams: {e}", exc_info=True)
            return 1
    
    return 0


if __name__ == '__main__':
    exit(main())