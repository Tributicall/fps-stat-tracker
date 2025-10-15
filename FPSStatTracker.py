import json
import os
from datetime import datetime

GAME_MODES = [
    "BR" ,"RANKED BATTLE ROYALE" ,"RESURGENCE", "RANKED RESURGENCE", "BR CASUAL", "RESURGENCE CASUAL", "BOOTCAMP", "PLUNDER"
]
TEAM_SIZES = {
    "Solo": 1,
    "Duo": 2,
    "Trio": 3,
    "Quads": 4
}

class Match:
    def __init__(self, kills, deaths, placement, mode, index, timestamp=None, lobby_size=150, team_size=4):
        self.kills = kills
        self.deaths = deaths
        self.placement = placement
        self.mode = mode
        self.index = index
        self.kdr = kills / deaths if deaths > 0 else float(kills)
        self.timestamp = timestamp or datetime.now().isoformat()
        self.lobby_size = lobby_size
        self.team_size = team_size

    def to_dict(self):
        return {
            "kills": self.kills,
            "deaths": self.deaths,
            "placement": self.placement,
            "mode": self.mode,
            "index": self.index,
            "kdr": self.kdr,
            "timestamp": self.timestamp,
            "lobby_size": self.lobby_size,
            "team_size": self.team_size
        }

    @staticmethod
    def from_dict(data):
        return Match(
            data["kills"],
            data["deaths"],
            data["placement"],
            data["mode"],
            data["index"],
            data.get("timestamp"),
            data.get("lobby_size", 150),
            data.get("team_size", 4)
        )

class FPSStatTracker:
    def __init__(self):
        self.matches = []
        self.player_name = ""
        self.load_history()

    def add_match(self, kills, deaths, placement, mode, lobby_size=150, team_size=4):
        match = Match(
            kills=kills,
            deaths=deaths,
            placement=placement,
            mode=mode,
            index=len(self.matches),
            lobby_size=lobby_size,
            team_size=team_size
        )
        self.matches.append(match)
        self.save_history()

    def save_history(self):
        data = {
            "matches": [m.to_dict() for m in self.matches],
            "player_name": self.player_name
        }
        with open("match_history.json", "w") as f:
            json.dump(data, f)

    def load_history(self):
        if os.path.exists("match_history.json"):
            with open("match_history.json", "r") as f:
                data = json.load(f)
                # Om filen är en lista (gammalt format), konvertera till nytt format
                if isinstance(data, list):
                    self.matches = [Match.from_dict(d) for d in data]
                    self.player_name = ""
                    self.save_history()
                else:
                    self.matches = [Match.from_dict(d) for d in data.get("matches", [])]
                    self.player_name = data.get("player_name", "")
        else:
            self.matches = []
            self.player_name = ""

    def get_stats(self, mode_filter=None, team_size_filter=None):
        matches = self.matches
        if mode_filter and mode_filter != "ALL":
            matches = [m for m in matches if m.mode == mode_filter]
        if team_size_filter:
            matches = [m for m in matches if m.team_size == team_size_filter]
        kills = sum(m.kills for m in matches)
        deaths = sum(m.deaths for m in matches)
        matches_count = len(matches)
        kdr = kills / deaths if deaths > 0 else float(kills)
        wins = sum(1 for m in matches if m.placement == 1)
        return kills, deaths, matches_count, kdr, wins

    def reset_stats(self):
        self.matches = []
        self.save_history()

    def set_player_name(self, name):
        self.player_name = name
        self.save_history()

    def start_tracking(self):
        pass  # Placeholder

    def stop_tracking(self):
        self.save_history()