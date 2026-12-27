import json
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

STATUSES = ("Da giocare", "In corso", "Completato", "Abbandonato")
BACKLOG_STATUSES = ("Da giocare", "In corso")


@dataclass
class Game:
    title: str
    platform: str
    status: str
    notes: str
    id: str = field(default_factory=lambda: uuid.uuid4().hex)

    def __post_init__(self):
        self.title = self.title.strip()
        self.platform = self.platform.strip()
        if not self.title:
            raise ValueError("Il titolo è obbligatorio.")
        if self.status not in STATUSES:
            raise ValueError(f"Stato non valido: {self.status}")

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Ogni gioco deve essere un oggetto.")
        return cls(
            id=str(data.get("id") or uuid.uuid4().hex),
            title=str(data.get("title") or ""),
            platform=str(data.get("platform") or ""),
            status=str(data.get("status") or STATUSES[0]),
            notes=str(data.get("notes") or ""),
        )


def default_storage_path():
    return Path.home() / ".game_backlog" / "games.json"


def load_games(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("Il file dei dati non contiene una lista di giochi.")
    return [Game.from_dict(item) for item in data]


def save_games(path, games):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        json.dump([asdict(game) for game in games], file, ensure_ascii=False, indent=2)
    temp_path.replace(path)


def filter_games(games, search="", status_filter="Backlog"):
    query = search.strip().casefold()
    result = []
    for game in games:
        if status_filter == "Backlog" and game.status not in BACKLOG_STATUSES:
            continue
        if status_filter not in ("Backlog", "Tutti") and game.status != status_filter:
            continue
        if query:
            searchable = " ".join(
                (game.title, game.platform, game.status, game.notes)
            ).casefold()
            if query not in searchable:
                continue
        result.append(game)
    return sorted(result, key=lambda game: game.title.casefold())
