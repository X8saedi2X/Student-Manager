# Student-Manager

A Python command-line app for adding, listing, finding, and deleting student records. Each record contains a numeric ID, a name, and a score.

## Run the app

You need Python 3. The app uses only the Python standard library.

Open a terminal in the project folder and run:

```sh
python main.py
```

## Menu

| Option | Action |
| --- | --- |
| `1` | Add a student by entering a name and a score. The app assigns the ID. |
| `2` | List students with their IDs, names, and scores. |
| `3` | Find a student by ID. |
| `4` | Delete a student by ID. |
| `5` | Exit. |

Names must contain 1 to 50 characters after trimming leading and trailing whitespace. Scores must be between 0 and 20 inclusive, with at most two decimal places (for example, `18.75`).

## Data storage

The app loads records from `students.json` in the current working directory. If the file is absent, it starts with an empty list. It saves data after adding a student or processing a deletion request. Run the app from the same directory each time to use the same data file.

## Project structure

| File | Role |
| --- | --- |
| [main.py](main.py) | Runs the menu, reads input, and prints results. |
| [manager.py](manager.py) | Manages student records in memory and loads and saves them as JSON. |
| [student.py](student.py) | Defines the student model, validates names and scores, and converts records to and from dictionaries. |
| [utils.py](utils.py) | Trims whitespace from names entered in the menu. |

## License

[MIT](LICENSE)
