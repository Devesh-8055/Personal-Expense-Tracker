# Personal Expense Tracker

A simple desktop application that helps users record, manage and analyze their daily expenses. It is built with **Python**, **Tkinter** and **SQLite**, and needs no extra libraries to be installed.

---

## Features

- **Add expenses** with date, category, amount and description
- **Edit and delete** any saved expense
- **Categorize expenses** (Food, Travel, Shopping, Bills, Health, Education, Entertainment, Other)
- **Monthly total** calculation for any chosen month
- **Expense history** table, sorted with the newest expense first
- **Category filter** to view only one type of expense
- **Summary cards** showing this month's total, all-time total and number of records
- **Permanent storage** using SQLite, so data stays saved after closing the app
- **Input checks** for wrong dates and wrong amounts

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3 | Main programming language |
| Tkinter | Creates the GUI (Graphical User Interface) |
| SQLite (`sqlite3` module) | Stores the expense records in a database file |
| `datetime` module | Checks and handles dates |

Tkinter, `sqlite3` and `datetime` all come built into Python, so there is nothing extra to install.

---

## Screenshots

> Add your screenshots here after running the project.
>
> Example:
> `![Main Screen](screenshots/main_screen.png)`

---

## Requirements

- Python 3.8 or higher
- Tkinter (already included with Python on Windows and macOS)

**Linux users:** if Tkinter is missing, install it with:

```bash
sudo apt install python3-tk
```

---

## How to Run

1. Download or clone the project:

```bash
git clone https://github.com/your-username/personal-expense-tracker.git
cd personal-expense-tracker
```

2. Run the program:

```bash
python expense_tracker.py
```

On some systems the command is `python3 expense_tracker.py`.

The database file `expenses.db` is created automatically the first time the program runs.

---

## How to Use

| Task | Steps |
|------|-------|
| Add an expense | Fill in date, category, amount and description, then click **Add** |
| Edit an expense | Click a row in the history table, change the values, then click **Update** |
| Delete an expense | Click a row in the history table, then click **Delete** and confirm |
| See a monthly total | Type the month as `YYYY-MM` (example: `2026-12`) and click **Show** |
| Filter history | Choose a category in the **Filter by category** box |
| Clear the form | Click **Clear** |

**Rules for input:**
- Date format must be `YYYY-MM-DD` (example: `2026-12-15`)
- Amount must be a number greater than 0

---

## Project Structure

```
personal-expense-tracker/
│
├── expense_tracker.py   # Main program (GUI + database code)
├── expenses.db          # Database file (created automatically, not uploaded to GitHub)
├── requirements.txt     # Dependencies list (none needed)
├── .gitignore           # Files that Git should ignore
├── LICENSE              # MIT License
└── README.md            # Project information
```

---

## Database Design

The app uses one table named `expenses`:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER (Primary Key, auto increment) | Unique number for each expense |
| `date` | TEXT | Date of the expense (`YYYY-MM-DD`) |
| `category` | TEXT | Category of the expense |
| `amount` | REAL | Amount spent |
| `description` | TEXT | Short note about the expense |

---

## How It Works (Short Explanation)

1. When the program starts, it connects to `expenses.db` and creates the `expenses` table if it does not exist.
2. The Tkinter window shows a form, summary cards and a history table.
3. Every Add, Update or Delete action runs an SQL (Structured Query Language) command and saves the change immediately.
4. The monthly total is found by adding up all amounts whose date starts with the chosen `YYYY-MM`.

---

## Future Improvements

- Category-wise report or pie chart
- Search box for descriptions
- Export records to a CSV (Comma Separated Values) file
- Monthly budget limit with a warning
- Dark mode

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Author

**Your Name**
GitHub: [your-username](https://github.com/your-username)
