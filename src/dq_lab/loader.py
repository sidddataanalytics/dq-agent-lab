"""Step 1: read a CSV file into memory.

Alteryx analogy: this is the Input Data tool. AS400 analogy: a READ
loop over a physical file, collecting every record.
"""


def load_rows(csv_path) -> list[dict]:
    """Read a CSV file and return its data rows as a list of dictionaries.

    Rules:
    - csv_path may be a text path (str) or a pathlib.Path.
    - The first line of the file is the header. It gives the dictionary
      keys (column names). It is NOT returned as a row.
    - Every value is kept as text (str). Nothing is converted to a
      number or a date here; the rules decide that later.
    - Leading and trailing spaces are removed from every value.
    - An empty cell becomes the empty string "".
    - Rows come back in file order. The first data row (the line after
      the header) is "row 1" everywhere else in this project.
    - The file is read as UTF-8.
    - A file that does not exist raises FileNotFoundError.
    - A file with only a header returns an empty list.

    Example: a file containing
        account_id,balance
        A1,10.50
    returns [{"account_id": "A1", "balance": "10.50"}].

    Hint: look at csv.DictReader in the standard library.
    """
    raise NotImplementedError("TODO: learner implements this")
