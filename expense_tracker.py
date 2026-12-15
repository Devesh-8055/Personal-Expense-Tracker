"""
Personal Expense Tracker  (improved interface)
Technologies: Python, Tkinter (GUI), SQLite (database)

Features:
1. Add daily expenses
2. Edit and delete expenses
3. Categorize expenses
4. Calculate total monthly expenditure
5. Display expense history (with category filter)
6. Save records permanently using SQLite
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

DB_NAME = "expenses.db"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health",
              "Education", "Entertainment", "Other"]

# Colours used in the interface (change them to restyle the app)
BG = "#f4f6f8"        # window background
HEADER = "#2c3e50"    # top banner
GREEN = "#27ae60"
BLUE = "#2980b9"
ORANGE = "#e67e22"
RED = "#c0392b"
GREY = "#7f8c8d"
FONT = "Arial"


# ---------------------------------------------------------------
# DATABASE PART
# ---------------------------------------------------------------
def connect_db():
    """Create the database file and table (if they don't exist yet)."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            category    TEXT NOT NULL,
            amount      REAL NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    return conn


# ---------------------------------------------------------------
# SMALL HELPER FUNCTIONS FOR THE LOOK OF THE APP
# ---------------------------------------------------------------
def make_button(parent, text, color, command):
    return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                     activebackground=color, activeforeground="white",
                     relief="flat", font=(FONT, 10, "bold"),
                     padx=16, pady=6, cursor="hand2")


def make_card(parent, title, color):
    """A coloured box showing a title and a big number. Returns (box, number_label)."""
    box = tk.Frame(parent, bg=color, padx=15, pady=10)
    tk.Label(box, text=title, bg=color, fg="white", font=(FONT, 10)).pack(anchor="w")
    value = tk.Label(box, text="0.00", bg=color, fg="white", font=(FONT, 20, "bold"))
    value.pack(anchor="w")
    return box, value


# ---------------------------------------------------------------
# APPLICATION PART
# ---------------------------------------------------------------
class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("900x700")
        self.root.minsize(820, 640)
        self.root.configure(bg=BG)

        self.conn = connect_db()
        self.selected_id = None  # id of the row chosen for edit/delete

        self.setup_styles()
        self.build_header()
        self.build_summary_cards()
        self.build_form()
        self.build_table()
        self.build_status_bar()

        self.load_expenses()
        self.update_summary()

    # ---------- Look and feel ----------
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=BG)
        style.configure("TLabel", background="white", font=(FONT, 10))
        style.configure("Card.TLabelframe", background="white", relief="flat")
        style.configure("Card.TLabelframe.Label", background="white",
                        foreground=HEADER, font=(FONT, 11, "bold"))
        style.configure("Treeview", rowheight=28, font=(FONT, 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"),
                        background=HEADER, foreground="white")
        style.map("Treeview.Heading", background=[("active", HEADER)])
        style.map("Treeview", background=[("selected", BLUE)],
                  foreground=[("selected", "white")])

        # Small fix so the striped rows show correctly on some Windows versions
        def fixed_map(option):
            return [e for e in style.map("Treeview", query_opt=option)
                    if e[:2] != ("!disabled", "!selected")]
        style.map("Treeview", foreground=fixed_map("foreground"),
                  background=fixed_map("background"))

    # ---------- Screen layout ----------
    def build_header(self):
        header = tk.Frame(self.root, bg=HEADER, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="Personal Expense Tracker", bg=HEADER, fg="white",
                 font=(FONT, 20, "bold")).pack()
        tk.Label(header, text="Record, manage and analyze your daily expenses",
                 bg=HEADER, fg="#bdc3c7", font=(FONT, 10)).pack()

    def build_summary_cards(self):
        row = tk.Frame(self.root, bg=BG)
        row.pack(fill="x", padx=15, pady=(12, 4))
        for col in range(3):
            row.columnconfigure(col, weight=1)

        card1, self.month_value = make_card(row, "This Month's Total", GREEN)
        card1.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        card2, self.all_value = make_card(row, "All-Time Total", BLUE)
        card2.grid(row=0, column=1, sticky="ew", padx=6)
        card3, self.count_value = make_card(row, "Total Records", ORANGE)
        card3.grid(row=0, column=2, sticky="ew", padx=(6, 0))

        # Month chooser (for the first card)
        chooser = tk.Frame(self.root, bg=BG)
        chooser.pack(fill="x", padx=15, pady=(2, 0))
        tk.Label(chooser, text="Show total for month (YYYY-MM):", bg=BG,
                 font=(FONT, 10)).pack(side="left")
        self.month_var = tk.StringVar(value=datetime.now().strftime("%Y-%m"))
        ttk.Entry(chooser, textvariable=self.month_var, width=10).pack(side="left", padx=6)
        make_button(chooser, "Show", GREEN, self.update_summary).pack(side="left")

    def build_form(self):
        form = ttk.LabelFrame(self.root, text="  Expense Details  ",
                              style="Card.TLabelframe", padding=12)
        form.pack(fill="x", padx=15, pady=10)

        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(form, textvariable=self.date_var, width=20).grid(row=1, column=0, padx=(0, 15), pady=(0, 8))

        ttk.Label(form, text="Category").grid(row=0, column=1, sticky="w")
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES,
                     state="readonly", width=18).grid(row=1, column=1, padx=(0, 15), pady=(0, 8))

        ttk.Label(form, text="Amount").grid(row=0, column=2, sticky="w")
        self.amount_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.amount_var, width=15).grid(row=1, column=2, padx=(0, 15), pady=(0, 8))

        ttk.Label(form, text="Description").grid(row=0, column=3, sticky="w")
        self.desc_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.desc_var, width=28).grid(row=1, column=3, pady=(0, 8))

        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=2, column=0, columnspan=4, sticky="w", pady=(4, 0))
        make_button(buttons, "Add", GREEN, self.add_expense).pack(side="left", padx=(0, 8))
        make_button(buttons, "Update", BLUE, self.update_expense).pack(side="left", padx=8)
        make_button(buttons, "Delete", RED, self.delete_expense).pack(side="left", padx=8)
        make_button(buttons, "Clear", GREY, self.clear_form).pack(side="left", padx=8)

    def build_table(self):
        frame = ttk.LabelFrame(self.root, text="  Expense History  ",
                               style="Card.TLabelframe", padding=10)
        frame.pack(fill="both", expand=True, padx=15, pady=(0, 6))

        # Filter by category
        top = tk.Frame(frame, bg="white")
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Filter by category:").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        box = ttk.Combobox(top, textvariable=self.filter_var, values=["All"] + CATEGORIES,
                           state="readonly", width=16)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", lambda e: self.load_expenses())

        # Table
        table_area = tk.Frame(frame, bg="white")
        table_area.pack(fill="both", expand=True)

        columns = ("id", "date", "category", "amount", "description")
        self.table = ttk.Treeview(table_area, columns=columns, show="headings", height=8)
        for col, width in zip(columns, (50, 110, 120, 100, 300)):
            self.table.heading(col, text=col.capitalize())
            self.table.column(col, width=width, anchor="center")
        self.table.tag_configure("odd", background="#eef3f7")
        self.table.tag_configure("even", background="white")
        self.table.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(table_area, orient="vertical", command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set)

        # When a row is clicked, copy its values into the form
        self.table.bind("<<TreeviewSelect>>", self.on_row_select)

    def build_status_bar(self):
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status_var, bg=HEADER, fg="white",
                 anchor="w", padx=10, pady=4, font=(FONT, 9)).pack(fill="x", side="bottom")

    # ---------- Helper functions ----------
    def get_valid_input(self):
        """Check the form values. Returns a tuple if valid, otherwise None."""
        date = self.date_var.get().strip()
        category = self.category_var.get()
        amount = self.amount_var.get().strip()
        description = self.desc_var.get().strip()

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Wrong Date", "Please enter date as YYYY-MM-DD.")
            return None

        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Wrong Amount", "Amount must be a number greater than 0.")
            return None

        return date, category, amount, description

    def clear_form(self):
        self.selected_id = None
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.category_var.set(CATEGORIES[0])
        self.amount_var.set("")
        self.desc_var.set("")
        self.table.selection_remove(self.table.selection())

    def load_expenses(self):
        """Fill the history table with saved records (newest first)."""
        for row in self.table.get_children():
            self.table.delete(row)

        chosen = self.filter_var.get()
        if chosen == "All":
            rows = self.conn.execute(
                "SELECT id, date, category, amount, description FROM expenses "
                "ORDER BY date DESC, id DESC").fetchall()
        else:
            rows = self.conn.execute(
                "SELECT id, date, category, amount, description FROM expenses "
                "WHERE category = ? ORDER BY date DESC, id DESC", (chosen,)).fetchall()

        for number, r in enumerate(rows):
            tag = "even" if number % 2 == 0 else "odd"
            self.table.insert("", "end", tags=(tag,),
                              values=(r[0], r[1], r[2], f"{r[3]:.2f}", r[4]))

    def on_row_select(self, event):
        selected = self.table.selection()
        if not selected:
            return
        values = self.table.item(selected[0])["values"]
        self.selected_id = values[0]
        self.date_var.set(values[1])
        self.category_var.set(values[2])
        self.amount_var.set(values[3])
        self.desc_var.set(values[4])
        self.status_var.set(f"Selected expense number {values[0]}. You can edit or delete it.")

    def update_summary(self):
        """Refresh the three coloured cards at the top."""
        month = self.month_var.get().strip()
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            messagebox.showerror("Wrong Month", "Please enter month as YYYY-MM (example: 2026-12).")
            return

        month_total = self.conn.execute(
            "SELECT SUM(amount) FROM expenses WHERE substr(date, 1, 7) = ?", (month,)).fetchone()[0] or 0
        all_total = self.conn.execute("SELECT SUM(amount) FROM expenses").fetchone()[0] or 0
        count = self.conn.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]

        self.month_value.config(text=f"{month_total:,.2f}")
        self.all_value.config(text=f"{all_total:,.2f}")
        self.count_value.config(text=str(count))
        self.status_var.set(f"Total spent in {month}: {month_total:,.2f}")

    def refresh_all(self):
        self.load_expenses()
        self.update_summary()
        self.clear_form()

    # ---------- Main actions ----------
    def add_expense(self):
        data = self.get_valid_input()
        if data is None:
            return
        self.conn.execute(
            "INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)", data)
        self.conn.commit()
        self.refresh_all()
        self.status_var.set("Expense added successfully.")

    def update_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("No Selection", "Click an expense in the history first.")
            return
        data = self.get_valid_input()
        if data is None:
            return
        self.conn.execute(
            "UPDATE expenses SET date=?, category=?, amount=?, description=? WHERE id=?",
            data + (self.selected_id,))
        self.conn.commit()
        self.refresh_all()
        self.status_var.set("Expense updated successfully.")

    def delete_expense(self):
        if self.selected_id is None:
            messagebox.showwarning("No Selection", "Click an expense in the history first.")
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete this expense?"):
            self.conn.execute("DELETE FROM expenses WHERE id=?", (self.selected_id,))
            self.conn.commit()
            self.refresh_all()
            self.status_var.set("Expense deleted.")


# ---------------------------------------------------------------
# START THE PROGRAM
# ---------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    ExpenseTracker(root)
    root.mainloop()
