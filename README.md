# Game Backlog

App desktop in Python e Tkinter per catalogare i giochi acquistati e ricordare cosa devi ancora giocare.

## Funzionalità

- Aggiungere, modificare ed eliminare giochi.
- Stati: Da giocare, In corso, Completato e Abbandonato.
- Note libere per ogni gioco.
- Ricerca per titolo, piattaforma, stato o note.
- Filtro Backlog per nascondere i giochi completati o abbandonati.
- Pulsante Segna completato per spostare rapidamente un gioco tra i completati.
- Salvataggio locale automatico in `~/.game_backlog/games.json`.

## Avvio

Requisito: Python 3.9 o successivo con Tkinter. Non sono necessarie dipendenze esterne.

```bash
python3 app.py
```

## Test

```bash
python3 -m unittest discover -s tests -t . -v
```
