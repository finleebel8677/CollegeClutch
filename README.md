# College Clutch

A mobile-first, two-team NFL college guessing game.

Hosted with GitHub Pages from the `main` branch.

## How to play

- Enter two team names and select a player category and season.
- A random NFL player name appears; there are no photos, stats, or player cards.
- Teams guess the college out loud.
- Tap **Got it · +1 point** when the team gets it right.
- Tap **Reveal college** to show the answer without awarding a point, or **Pass turn** to end the turn.
- Each turn has a 15-second timer and teams alternate.

## Player data

The League-wide starters category loads the selected season's historical roster from nflverse and selects players marked as first on their depth chart, with a recorded college. The app currently uses only player names during the guessing round and reveals the college on request or when the turn ends.

The other categories (Pro Bowl, First-Team All-Pro, Super Bowl roster, and Rookie of the Year) remain visible in the selector but need verified season-by-season lists before they can be enabled. They are not filled with guessed or fabricated records.

## GitHub Pages

Open **Settings → Pages**, choose **Deploy from a branch**, select **main** and **/(root)**, then save. The site will be published at `https://finleebel8677.github.io/CollegeClutch/` after GitHub finishes deploying.

## Data source

Historical roster records are loaded from nflverse's roster releases. The nflverse roster dataset includes season, team, position, depth-chart position, player name, and college fields. See [nflverse roster loader](https://github.com/nflverse/nflreadr/blob/main/R/load_rosters.R) and [roster data pipeline](https://github.com/nflverse/nflverse-rosters).


## Player data sources

- Rookie of the Year winners (AP Offensive and Defensive Rookie of the Year), 2015–2025: verified annual award winners and college records.
- Pro Bowl and AP First-Team All-Pro selections, 2015–2025: CollegeFootballDigest's NFL honors dataset, sourced from Wikipedia and licensed CC BY-SA 4.0. Player profile pages provide the college attended.
- League-wide starters and Super Bowl participant-team season rosters, 2015–2025: nflverse historical roster releases, including player names, teams, positions, depth-chart positions, and colleges.
- Super Bowl participant teams are mapped by NFL season. The Super Bowl pool draws from both participating teams' season rosters, not only the 46/active game-day list.

The honors dataset is credited in the app. Changes derived from Wikipedia's CC BY-SA 4.0 material are subject to the same share-alike license.
