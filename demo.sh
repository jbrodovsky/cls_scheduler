#!/usr/bin/env bash
# Demo script for Central League Soccer Scheduler
# Demonstrates the CLI with example fixtures

set -e

echo "🎯 Running Central League Soccer Scheduler Demo"
echo ""

# Run Scenario 1: Basic crossover schedule
echo "📋 Scenario 1: Basic 2-tier crossover (5 games, 6 teams)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
uv run scheduler tests/fixtures/scenario_1_teams.csv \
    --season Spring \
    --output output/scenario_1

echo ""
echo "✅ Demo complete! Check output/scenario_1/ for results."
