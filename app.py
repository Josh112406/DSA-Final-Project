from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from search_engine import SearchEngine


class SearchApp(tk.Tk):
    def __init__(self, engine: SearchEngine) -> None:
        super().__init__()
        self.engine = engine
        self.current_results: list[dict[str, object]] = []
        self.corrected_query = ""

        self.title("DSA Search Engine")
        self.geometry("960x640")
        self.minsize(760, 520)
        self.configure(bg="#f8fafc")

        self._build_ui()

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg="#0f172a", padx=20, pady=14)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="DSA Search Engine",
            font=("Segoe UI", 16, "bold"),
            fg="#f8fafc",
            bg="#0f172a",
        ).pack(side=tk.LEFT)

        stats = f"{len(self.engine.documents)} docs  |  {len(self.engine.word_freq)} unique words"
        tk.Label(
            header,
            text=stats,
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#0f172a",
        ).pack(side=tk.RIGHT)

        search_frame = tk.Frame(self, bg="#f8fafc", padx=20, pady=14)
        search_frame.pack(fill=tk.X)

        self.query_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.query_var,
            font=("Segoe UI", 12),
            relief=tk.SOLID,
            bd=1,
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.search_entry.bind("<KeyRelease>", self._on_key_release)
        self.search_entry.bind("<Return>", lambda _e: self.run_search())
        self.search_entry.bind("<Down>", self._focus_suggestions)
        self.search_entry.focus_set()

        tk.Button(
            search_frame,
            text="Search",
            command=self.run_search,
            font=("Segoe UI", 10, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief=tk.FLAT,
            padx=18,
            pady=7,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(10, 0))

        self.suggest_list = tk.Listbox(
            self,
            font=("Segoe UI", 10),
            height=5,
            activestyle="none",
            bg="white",
            fg="#0f172a",
            selectbackground="#dbeafe",
            selectforeground="#1e3a8a",
            relief=tk.SOLID,
            bd=1,
        )
        self.suggest_list.bind("<<ListboxSelect>>", self._apply_suggestion)
        self.suggest_list.bind("<Return>", self._apply_suggestion)

        self.did_you_mean_frame = tk.Frame(self, bg="#fef3c7", padx=20, pady=8)
        self.did_you_mean_label = tk.Label(
            self.did_you_mean_frame,
            text="",
            font=("Segoe UI", 10),
            bg="#fef3c7",
            fg="#92400e",
        )
        self.did_you_mean_label.pack(side=tk.LEFT)
        self.did_you_mean_btn = tk.Button(
            self.did_you_mean_frame,
            text="",
            command=self._use_correction,
            font=("Segoe UI", 10, "bold underline"),
            bg="#fef3c7",
            fg="#1d4ed8",
            activebackground="#fef3c7",
            relief=tk.FLAT,
            cursor="hand2",
        )
        self.did_you_mean_btn.pack(side=tk.LEFT, padx=(4, 0))

        self.status_label = tk.Label(
            self,
            text="Type a query to search (e.g., dijkstra, binary search, cache memory).",
            font=("Segoe UI", 9),
            bg="#f8fafc",
            fg="#475569",
            anchor="w",
            padx=20,
        )
        self.status_label.pack(fill=tk.X, pady=(0, 6))

        body = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 16))

        left_frame = tk.Frame(body, bg="white", bd=1, relief=tk.SOLID)
        self.results_list = tk.Listbox(
            left_frame,
            font=("Segoe UI", 10),
            bg="white",
            fg="#0f172a",
            selectbackground="#eff6ff",
            selectforeground="#1e3a8a",
            relief=tk.FLAT,
            activestyle="none",
        )
        self.results_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        self.results_list.bind("<<ListboxSelect>>", self._show_selected_doc)

        left_scroll = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.results_list.yview)
        left_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.results_list.config(yscrollcommand=left_scroll.set)

        right_frame = tk.Frame(body, bg="white", bd=1, relief=tk.SOLID)
        self.doc_text = tk.Text(
            right_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            bg="white",
            fg="#1e293b",
            relief=tk.FLAT,
            padx=14,
            pady=12,
            state=tk.DISABLED,
        )
        self.doc_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_scroll = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.doc_text.yview)
        right_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.doc_text.config(yscrollcommand=right_scroll.set)

        body.add(left_frame, weight=2)
        body.add(right_frame, weight=3)

    def _on_key_release(self, event: tk.Event) -> None:
        if event.keysym in ("Return", "Up", "Down", "Escape"):
            if event.keysym == "Escape":
                self._hide_suggestions()
            return

        raw = self.query_var.get()
        if not raw or raw.endswith(" "):
            self._hide_suggestions()
            return

        last_word = raw.split()[-1]
        suggestions = self.engine.autocomplete(last_word, limit=6)
        if not suggestions or suggestions == [last_word.lower()]:
            self._hide_suggestions()
            return

        self.suggest_list.delete(0, tk.END)
        for word in suggestions:
            self.suggest_list.insert(tk.END, word)
        self.suggest_list.config(height=min(6, len(suggestions)))
        self.suggest_list.pack(fill=tk.X, padx=20, pady=(0, 8), before=self.status_label)

    def _focus_suggestions(self, _event: tk.Event) -> None:
        if self.suggest_list.winfo_ismapped() and self.suggest_list.size() > 0:
            self.suggest_list.focus_set()
            self.suggest_list.selection_set(0)

    def _hide_suggestions(self) -> None:
        if self.suggest_list.winfo_ismapped():
            self.suggest_list.pack_forget()

    def _apply_suggestion(self, _event: tk.Event) -> None:
        sel = self.suggest_list.curselection()
        if not sel:
            return
        chosen = self.suggest_list.get(sel[0])
        parts = self.query_var.get().split()
        if parts:
            parts[-1] = chosen
        else:
            parts = [chosen]
        self.query_var.set(" ".join(parts))
        self._hide_suggestions()
        self.search_entry.focus_set()
        self.search_entry.icursor(tk.END)
        self.run_search()

    def _use_correction(self) -> None:
        if self.corrected_query:
            self.query_var.set(self.corrected_query)
            self.run_search()

    def run_search(self) -> None:
        self._hide_suggestions()
        query = self.query_var.get().strip()
        if not query:
            self.status_label.config(text="Enter a search term.")
            return

        corrected, changes = self.engine.autocorrect_query(query)
        if changes:
            self.corrected_query = corrected
            self.did_you_mean_label.config(text="Did you mean:")
            self.did_you_mean_btn.config(text=corrected)
            if not self.did_you_mean_frame.winfo_ismapped():
                self.did_you_mean_frame.pack(fill=tk.X, padx=20, pady=(0, 8), before=self.status_label)
        else:
            self.corrected_query = ""
            if self.did_you_mean_frame.winfo_ismapped():
                self.did_you_mean_frame.pack_forget()

        self.current_results = self.engine.search(query, limit=10)
        self.results_list.delete(0, tk.END)

        if not self.current_results:
            self.status_label.config(text=f'No results found for "{query}".')
            self._set_doc_preview("")
            return

        self.status_label.config(text=f'Found {len(self.current_results)} ranked result(s) for "{query}".')
        for idx, item in enumerate(self.current_results, start=1):
            line = f"#{idx}  {item['title']}  ({item['filename']})  [score: {item['score']:.3f}]"
            self.results_list.insert(tk.END, line)

        self.results_list.selection_set(0)
        self._show_doc(0)

    def _show_selected_doc(self, _event: tk.Event) -> None:
        sel = self.results_list.curselection()
        if sel:
            self._show_doc(sel[0])

    def _show_doc(self, index: int) -> None:
        item = self.current_results[index]
        text = (
            f"File: {item['filename']}\n"
            f"TF-IDF Score: {item['score']:.4f}\n"
            f"{'-' * 60}\n\n"
            f"{item['content']}"
        )
        self._set_doc_preview(text)

    def _set_doc_preview(self, text: str) -> None:
        self.doc_text.config(state=tk.NORMAL)
        self.doc_text.delete("1.0", tk.END)
        self.doc_text.insert("1.0", text)
        self.doc_text.config(state=tk.DISABLED)


def main() -> None:
    docs_dir = Path(__file__).resolve().parent / "dataset" / "docs"
    engine = SearchEngine(docs_dir)
    app = SearchApp(engine)
    app.mainloop()


if __name__ == "__main__":
    main()
