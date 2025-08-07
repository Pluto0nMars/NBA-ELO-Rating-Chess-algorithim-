from nba_api.stats.endpoints import leaguegamefinder
import pandas as pd

#gamefinder = leaguegamefinder.LeagueGameFinder(season_nullable='2023-24')
# games = gamefinder.get_data_frames()[0]
# print(games.columns)


def get_game_data():
    gamefinder = leaguegamefinder.LeagueGameFinder(season_nullable='2022-23')
    games = gamefinder.get_data_frames()[0]
    games = games.sort_values('GAME_DATE')
    return games

def update_elo(winner_elo, loser_elo, k=20):
    expected_win = 1 / (1 + 10 ** ((loser_elo - winner_elo) / 400))
    new_winner_elo = winner_elo + k *(1 - expected_win)
    new_loser_elo = loser_elo + k *(0 - (1 - expected_win))
    return new_winner_elo, new_loser_elo

def calculate_teams_elos(with_history=False):
    games = get_game_data()
    team_elos = {}
    base_elo = 1500

    team_names = {}

    elo_history = {}

    grouped = games.groupby('GAME_ID')

    for game_id, group in grouped:
        
        if len(group) != 2:
            continue #skip if not both teams

        team1 = group.iloc[0]
        team2 = group.iloc[1]
        team1_name = team1['TEAM_NAME']
        team2_name = team2['TEAM_NAME']
        team1_id = team1['TEAM_ABBREVIATION']
        team2_id = team2['TEAM_ABBREVIATION']
        team1_pts = team1['PTS']
        team2_pts = team2['PTS']

        team_names[team1_id] = team1_name
        team_names[team2_id] = team2_name

        #initialize elo if new team
        team_elos.setdefault(team1_id, base_elo)
        team_elos.setdefault(team2_id, base_elo)

        elo_history.setdefault(team1_id,[])
        elo_history.setdefault(team2_id,[])

        #Determine the wineer and update Elos
        if team1_pts > team2_pts:
            team_elos[team1_id], team_elos[team2_id] = update_elo(team_elos[team1_id], team_elos[team2_id])
        else:
            team_elos[team2_id], team_elos[team1_id] = update_elo(team_elos[team2_id], team_elos[team1_id])
        #If (somehow) tied skip

        #save elo after each game
        elo_history[team1_id].append(round(team_elos[team1_id], 2))
        elo_history[team2_id].append(round(team_elos[team2_id], 2))
    if with_history:
        return elo_history
    else:
        return {
            abbrev: {
                "name": team_names[abbrev],
                "elo": round(elo, 2)
            }
            for abbrev, elo in sorted(team_elos.items(), key=lambda x: x[1], reverse=True)
        }
    
if __name__ == "__main__":
    import matplotlib.pyplot as plt

    # Get Elo history
    elo_history = calculate_teams_elos(with_history=True)

    # Select teams to plot (or plot all)
    selected_teams = ["DEN", "BOS", "GSW", "LAL", "CLE", "MIA"]  # or list(elo_history.keys())

    plt.figure(figsize=(12, 6))

    for team in selected_teams:
        if team in elo_history:
            plt.plot(range(1, len(elo_history[team]) + 1), elo_history[team], label=team)

    plt.title("NBA Elo Ratings Over Time (2022–23)")
    plt.xlabel("Game Number")
    plt.ylabel("Elo Rating")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
