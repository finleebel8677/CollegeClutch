# College Clutch

A mobile-first, two-team NFL college guessing game.

## Current build

- Team-name setup
- Category and season selectors
- 15-second turn timer
- Alternating turns, scoring, college guesses, pass and reveal controls
- Responsive iPhone-friendly interface

## Player data

Gameplay remains disabled until verified player pools are added to `data/player-pools.json`. This is intentional: the game should not invent player names, teams, colleges, awards, or historical roster membership.

The data file will use keys such as `pro_bowl_2015`, `all_pro_2015`, `super_bowl_2015`, `rookie_2015`, and `starters_2015`. Each entry should include a stable `id`, `name`, `nfl_team`, `position`, and `college`.

## GitHub Pages

In the repository, open **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/(root)**, then save. The site will be published at `https://finleebel8677.github.io/CollegeClutch/` after GitHub finishes deploying.

## Data source direction

Use the nflverse historical player and roster datasets for player identity, college, team, and position, then join season-specific award and Pro Bowl / Super Bowl / starter lists from reliable historical records. Validate each pool before publishing it.
