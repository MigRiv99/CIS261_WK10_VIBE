# CIS261_WK10_VIBE

Usage
-----

Run the simple CLI to manage student records and scores:

```
python3 VIBE.py
```

Commands: `add`, `score`, `list`, `report`, `save`, `load`, `exit`.

The program saves/loads records as JSON (default file `students.json`).

Data requirements:
- Student name (string)
- Student ID (string)
- Three test scores (floats): Test 1, Test 2, Test 3
- Calculated average score (float) — average of the three tests
- Calculated letter grade (string): A=90-100, B=80-89, C=70-79, D=60-69, F=below 60

The program saves/loads records as JSON in `student_grades.txt` by default.

Exit: press `ESC` then Enter at the main prompt, or type `exit`.

Storage format:
- By default the program uses a pipe-delimited text file `student_grades.txt` with one student per line in the format:

	name|id|test1|test2|test3|average|grade

	Empty test fields are allowed (left blank). The loader also accepts the legacy JSON array format.
