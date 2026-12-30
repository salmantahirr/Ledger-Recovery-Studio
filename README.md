# Recovering a library loan register

Can the desk restore a known circulation state after an incorrect return without permitting two active loans for one volume?

## Reproduce

Use Python 3.12.  Run python release.py with Python 3.12 to stage the source in a disposable folder and verify both stage and promoted outputs. Deployment is local only.

Run from the project directory with assertions enabled.

`python main.py`

## Design

A book has one catalogue identity and may have many historical loans. A partial unique index covers only unreturned loans, allowing history to survive the next checkout. Generate 1,000 books and issue 800 loans in a disposable SQLite folder. Turn foreign keys on for the writer. Bind the search key and inspect the query plan before taking the snapshot.

Back up the committed state, return book 4 and issue it to next. Restore the earlier snapshot into an independent memory database and read the holder again.

## Evidence

A second loan for volume 4 violates uniqueness. An attempt on volume 1001 violates the foreign key. Both failures leave the transaction boundary intact. The lookup uses the active index. The restored holder is demo while the changed register returns next. Both the integrity check and the foreign key check pass. See results.txt for captured output.

## Limits and next step

Keep a protected copy outside the device. An in-process restoration proves readability but cannot measure recovery from storage loss. Rehearse replay of legitimate changes after the snapshot.

[Reference](https://docs.python.org/3/library/sqlite3.html)
