#!/usr/bin/env python3
"""Test script for team grouping functionality.

This script demonstrates how the team grouper works:
1. Loads teams from CSV
2. Groups by gender/age/tier
3. Subdivides by geographic distance
4. Shows the resulting group structure
"""

from cls_scheduler import (
    load_teams_from_csv,
    group_teams_for_season,
    Season,
    to_table
)


def main():
    """Run team grouping test."""
    print("=" * 80)
    print("TEAM GROUPING DEMONSTRATION")
    print("=" * 80)
    print()

    # Load all teams
    print("Loading teams from cleaned-data.csv...")
    teams = load_teams_from_csv("cleaned-data.csv")
    print(f"✓ Loaded {len(teams)} teams")
    print()

    # Group teams for Fall season (8 games)
    print("Grouping teams for Fall season (target: 8 games)...")
    groups = group_teams_for_season(teams, Season.FALL)
    print(f"✓ Created {len(groups)} groups")
    print()

    # Display group summary
    print("=" * 80)
    print("GROUP SUMMARY")
    print("=" * 80)
    print()

    for group in sorted(groups, key=lambda g: (g.age, g.gender, g.tier, g.division_label)):
        print(f"Group: {group.group_id}")
        print(f"  Size: {group.size} teams")
        print(f"  Demographics: U{group.age} {group.gender.upper()} Tier {group.tier}")
        print(f"  Division: {group.division_label}")

        if group.has_locations:
            center_lat, center_lon = group.get_center_point()
            print(f"  Geographic Center: ({center_lat:.4f}, {center_lon:.4f})")
        else:
            missing = sum(1 for t in group.teams
                         if t.latitude is None or t.longitude is None)
            print(f"  ⚠ {missing}/{group.size} teams missing location data")

        print(f"  Teams:")
        for team in sorted(group.teams, key=lambda t: t.team_name):
            loc_status = "✓" if team.latitude and team.longitude else "✗"
            print(f"    [{loc_status}] {team.team_name} ({team.club_name})")

        print()

    # Show statistics by team count
    print("=" * 80)
    print("GROUPING STATISTICS")
    print("=" * 80)
    print()

    size_distribution = {}
    for group in groups:
        size = group.size
        size_distribution[size] = size_distribution.get(size, 0) + 1

    print("Group sizes:")
    for size in sorted(size_distribution.keys()):
        count = size_distribution[size]
        print(f"  {size} teams: {count} group(s)")

    print()

    # Show which demographics were split
    demo_groups = {}
    for group in groups:
        key = (group.age, group.gender, group.tier)
        if key not in demo_groups:
            demo_groups[key] = []
        demo_groups[key].append(group)

    split_groups = {k: v for k, v in demo_groups.items() if len(v) > 1}

    if split_groups:
        print("Demographics that were subdivided:")
        for (age, gender, tier), group_list in sorted(split_groups.items()):
            total_teams = sum(g.size for g in group_list)
            divisions = [g.division_label for g in group_list]
            print(f"  U{age} {gender.upper()} Tier {tier}: {total_teams} teams → {len(group_list)} divisions ({', '.join(divisions)})")
    else:
        print("No demographics required subdivision")

    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
