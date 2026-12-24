import json
import os
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Optional
from uuid import uuid4

from student import Student

if os.name == "nt":
    import msvcrt
else:
    import fcntl


class StudentStorageError(Exception):
    """A student file could not be loaded or saved."""


class StudentFileChangedError(StudentStorageError):
    """The file on disk no longer matches the loaded version."""


@dataclass
class InvalidStudentRecord:
    position: int
    fields: dict
    errors: dict


@dataclass
class StudentFile:
    students: list
    invalid_records: list
    original_bytes: Optional[bytes] = None


def load_students(path):
    path = Path(path)
    try:
        original_bytes = path.read_bytes()
        records = json.loads(original_bytes.decode("utf-8-sig"))
    except FileNotFoundError:
        return StudentFile([], [])
    except json.JSONDecodeError as error:
        raise StudentStorageError(
            f"Cannot read '{path}': invalid JSON at line {error.lineno}, "
            f"column {error.colno} ({error.msg})."
        ) from error
    except UnicodeDecodeError as error:
        raise StudentStorageError(f"Cannot read '{path}': expected UTF-8 text.") from error
    except (OSError, ValueError, RecursionError) as error:
        raise StudentStorageError(f"Cannot read '{path}': {error}.") from error

    if not isinstance(records, list):
        raise StudentStorageError(f"Cannot read '{path}': expected a list of student records.")

    students = []
    invalid_records = []
    student_ids = set()
    for position, record in enumerate(records, start=1):
        fields = record if isinstance(record, dict) else {}
        errors = student_record_errors(fields, student_ids)
        if errors:
            invalid_records.append(InvalidStudentRecord(position, fields, errors))
        else:
            student = Student.from_dict(fields)
            students.append(student)
            student_ids.add(student.id)
    return StudentFile(students, invalid_records, original_bytes)


def student_record_errors(fields, student_ids):
    errors = {}
    student_id = fields.get("id")
    if "id" not in fields:
        errors["id"] = "missing field"
    elif type(student_id) is not int or student_id < 1:
        errors["id"] = "must be a positive integer"
    elif student_id in student_ids:
        errors["id"] = f"student ID {student_id} is already in use"

    name = fields.get("name")
    if "name" not in fields:
        errors["name"] = "missing field"
    elif not isinstance(name, str) or not name.strip() or not Student.is_validate_name(name):
        errors["name"] = "must be a non-blank string of up to 50 characters"
    else:
        try:
            name.encode("utf-8")
        except UnicodeEncodeError:
            errors["name"] = "contains invalid Unicode"

    score = fields.get("score")
    if "score" not in fields:
        errors["score"] = "missing field"
    elif type(score) not in (int, float):
        errors["score"] = "must be a number"
    elif not Student.is_validate_score(score) or not Student.has_max_two_decimals(score):
        errors["score"] = "must be between 0 and 20 with at most 2 decimal places"
    return errors


def save_students(path, students, *, expected_bytes, create_backup=False):
    path = Path(path)
    backup_path = None
    try:
        content = json.dumps([student.to_dict() for student in students], allow_nan=False).encode("utf-8")
        with _save_lock(path):
            try:
                current_bytes = path.read_bytes()
            except FileNotFoundError:
                current_bytes = None
            if current_bytes != expected_bytes:
                if expected_bytes is None:
                    message = "the file already exists. Load it with option 5 before saving."
                else:
                    message = "the file changed or was removed since the last load or save."
                raise StudentFileChangedError(f"Cannot save '{path}': {message}")
            with TemporaryDirectory(dir=path.parent) as directory:
                temporary_path = Path(directory) / path.name
                temporary_path.write_bytes(content)
                if create_backup and current_bytes is not None:
                    backup_path = _backup_original(path, current_bytes)
                temporary_path.replace(path)
    except (OSError, TypeError, ValueError) as error:
        raise StudentStorageError(f"Cannot save '{path}': {error}.") from error
    return content, backup_path


@contextmanager
def _save_lock(path):
    lock_dir = path.parent / "backup"
    lock_dir.mkdir(exist_ok=True)
    with (lock_dir / f".{path.name}.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise StudentStorageError(f"Cannot lock '{path}' for saving: {error}. Try again.") from error
        yield


def _backup_original(path, content):
    backup_dir = path.parent / "backup"
    try:
        backup_dir.mkdir(exist_ok=True)
        backup_path = backup_dir / f"{path.stem}.backup-{uuid4().hex}{path.suffix}"
        with TemporaryDirectory(dir=backup_dir) as directory:
            temporary_backup = Path(directory) / path.name
            temporary_backup.write_bytes(content)
            temporary_backup.replace(backup_path)
        return backup_path
    except OSError as error:
        raise StudentStorageError(f"Cannot back up '{path}' in '{backup_dir}': {error}.") from error
