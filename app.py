from calculate_elo import calculate_teams_elos
from flask import Flask, jsonify
from flask_cors import CORS
from nba_api.stats.endpoints import leaguegamefinder
import pandas as pd

app = Flask(__name__)
CORS(app)

@app.route('/games')
def get_games():
    gamefinder = leaguegamefinder.LeagueGameFinder(season_nullable='2023-24')
    games = gamefinder.get_data_frames()[0]
    print(games.columns)
    return jsonify(games.head(10).to_dict(orient="records"))

@app.route('/elo')
def elo_ratings():
    elos = calculate_teams_elos()
    return jsonify(elos)

@app.route('/elo-history')
def elo_history():
    history = calculate_teams_elos(with_history=True)
    return jsonify(history)


if __name__ == '__main__':
    app.run(debug=True)
