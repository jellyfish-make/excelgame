import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from catalog import (
    STATUSES,
    Game,
    default_storage_path,
    filter_games,
    load_games,
    save_games,
)

FILTER_OPTIONS = ("Backlog", "Tutti", *STATUSES)


class GameDialog(tk.Toplevel):
    def __init__(self, parent, game=None):
        super().__init__(parent)
        self.result = None
        self.game = game
        self.title("Modifica gioco" if game else "Aggiungi gioco")
        self.resizable(False, False)
        self.transient(parent)

        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)

        self.title_var = tk.StringVar(value=game.title if game else "")
        self.platform_var = tk.StringVar(value=game.platform if game else "")
        self.status_var = tk.StringVar(value=game.status if game else STATUSES[0])

        ttk.Label(frame, text="Titolo:").grid(row=0, column=0, sticky="w", pady=4)
        title_entry = ttk.Entry(frame, textvariable=self.title_var, width=40)
        title_entry.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Piattaforma:").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frame, textvariable=self.platform_var, width=40).grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Stato:").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(
            frame,
            textvariable=self.status_var,
            values=STATUSES,
            state="readonly",
            width=37,
        ).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Note:").grid(row=3, column=0, sticky="nw", pady=4)
        self.notes_text = tk.Text(frame, width=40, height=5, wrap="word")
        self.notes_text.grid(row=3, column=1, sticky="ew", pady=4)
        if game:
            self.notes_text.insert("1.0", game.notes)

        buttons = ttk.Frame(frame)
        buttons.grid(row=4, column=0, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(buttons, text="Annulla", command=self.destroy).pack(
            side="right", padx=(4, 0)
        )
        ttk.Button(buttons, text="Salva", command=self.save).pack(side="right")

        frame.columnconfigure(1, weight=1)
        title_entry.focus_set()
        self.grab_set()

    def save(self):
        try:
            game = Game(
                title=self.title_var.get(),
                platform=self.platform_var.get(),
                status=self.status_var.get(),
                notes=self.notes_text.get("1.0", "end-1c"),
            )
        except ValueError as exc:
            messagebox.showerror("Dati non validi", str(exc), parent=self)
            return
        if self.game:
            game.id = self.game.id
        self.result = game
        self.destroy()


class GameBacklogApp:
    def __init__(self, root, storage_path=None):
        self.root = root
        self.storage_path = Path(storage_path) if storage_path else default_storage_path()
        self.games = []
        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="Backlog")
        self.count_var = tk.StringVar()

        root.title("Game Backlog")
        root.geometry("900x550")
        root.minsize(650, 400)

        main = ttk.Frame(root, padding=10)
        main.pack(fill="both", expand=True)

        filters = ttk.Frame(main)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Cerca:").pack(side="left")
        ttk.Entry(filters, textvariable=self.search_var, width=35).pack(
            side="left", padx=(4, 12)
        )
        ttk.Label(filters, text="Stato:").pack(side="left")
        filter_box = ttk.Combobox(
            filters,
            textvariable=self.filter_var,
            values=FILTER_OPTIONS,
            state="readonly",
            width=15,
        )
        filter_box.pack(side="left", padx=(4, 0))
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        self.search_var.trace_add("write", lambda *_: self.refresh())

        table = ttk.Frame(main)
        table.pack(fill="both", expand=True)

        columns = ("title", "platform", "status", "notes")
        self.tree = ttk.Treeview(table, columns=columns, show="headings")
        headings = {
            "title": "Titolo",
            "platform": "Piattaforma",
            "status": "Stato",
            "notes": "Note",
        }
        widths = {"title": 220, "platform": 130, "status": 110, "notes": 350}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w")

        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda event: self.edit_game())

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Aggiungi", command=self.add_game).pack(side="left")
        ttk.Button(buttons, text="Modifica", command=self.edit_game).pack(
            side="left", padx=(4, 0)
        )
        ttk.Button(buttons, text="Segna completato", command=self.complete_game).pack(
            side="left", padx=(4, 0)
        )
        ttk.Button(buttons, text="Elimina", command=self.delete_game).pack(
            side="left", padx=(4, 0)
        )
        ttk.Label(main, textvariable=self.count_var).pack(anchor="w", pady=(6, 0))

        try:
            self.games = load_games(self.storage_path)
        except (OSError, ValueError) as exc:
            messagebox.showerror(
                "Errore di lettura",
                f"Impossibile leggere i dati salvati:\n{exc}",
                parent=root,
            )
        self.refresh()

    def refresh(self):
        games = filter_games(self.games, self.search_var.get(), self.filter_var.get())
        children = self.tree.get_children()
        if children:
            self.tree.delete(*children)
        for game in games:
            self.tree.insert(
                "",
                "end",
                iid=game.id,
                values=(
                    game.title,
                    game.platform,
                    game.status,
                    game.notes.replace("\n", " "),
                ),
            )
        self.count_var.set(f"{len(games)} giochi visibili")

    def selected_game(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo(
                "Nessun gioco selezionato",
                "Seleziona prima un gioco dalla lista.",
                parent=self.root,
            )
            return None
        game_id = selection[0]
        return next((game for game in self.games if game.id == game_id), None)

    def add_game(self):
        dialog = GameDialog(self.root)
        self.root.wait_window(dialog)
        if dialog.result is not None:
            self.games.append(dialog.result)
            self.save()

    def edit_game(self):
        game = self.selected_game()
        if game is None:
            return
        dialog = GameDialog(self.root, game)
        self.root.wait_window(dialog)
        if dialog.result is not None:
            self.games = [
                dialog.result if item.id == game.id else item for item in self.games
            ]
            self.save()

    def complete_game(self):
        game = self.selected_game()
        if game is None:
            return
        if game.status == "Completato":
            messagebox.showinfo(
                "Già completato",
                f"\"{game.title}\" è già tra i giochi completati.",
                parent=self.root,
            )
            return
        game.status = "Completato"
        self.save()

    def delete_game(self):
        game = self.selected_game()
        if game is None:
            return
        if messagebox.askyesno(
            "Elimina gioco", f"Eliminare \"{game.title}\"?", parent=self.root
        ):
            self.games = [item for item in self.games if item.id != game.id]
            self.save()

    def save(self):
        try:
            save_games(self.storage_path, self.games)
        except OSError as exc:
            messagebox.showerror(
                "Errore di salvataggio",
                f"Impossibile salvare i dati:\n{exc}",
                parent=self.root,
            )
        self.refresh()


def main():
    root = tk.Tk()
    GameBacklogApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
