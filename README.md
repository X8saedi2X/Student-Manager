# Student-Manager

A Python command-line app for adding, listing, finding, and deleting student records. Each record contains a numeric ID, a name, and a score.

## Run the app

You need Python 3.7 or later. The app uses only the Python standard library.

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
| `5` | Load students from `students.json`. |
| `6` | Save the current list to `students.json`. |
| `7` | Exit. The app asks before discarding unsaved changes. |

Names must contain 1 to 50 characters after trimming leading and trailing whitespace. Scores must be between 0 and 20 inclusive, with at most two decimal places (for example, `18.75`).

## Data storage

The app starts with an empty list. Use option `5` to load `students.json` from the current working directory. Additions and deletions stay in memory until you save with option `6`. If another session changes the file, the app leaves it unchanged and reports the conflict.

If a readable JSON file contains invalid records, the app loads the valid ones. When saving, you can repair or skip each invalid record. The app backs up the original in `backup/` before replacing it.

## Project structure

| File | Role |
| --- | --- |
| [main.py](main.py) | Runs the menu, reads input, and prints results. |
| [manager.py](manager.py) | Manages student records in memory. |
| [json_storage.py](json_storage.py) | Loads, validates, saves, and backs up JSON data. |
| [student.py](student.py) | Defines the student model, validates names and scores, and converts records to and from dictionaries. |
| [utils.py](utils.py) | Trims whitespace from names entered in the menu. |

## License

[MIT](LICENSE)
