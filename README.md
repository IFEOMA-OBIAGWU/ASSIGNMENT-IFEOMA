# Student Performance Analyzer

GitHub repository: https://github.com/IFEOMA-OBIAGWU/ASSIGNMENT-IFEOMA

A beginner-friendly Python command-line program that reads student scores from a CSV file, calculates totals and averages, assigns grades and pass/fail results, and creates a class summary.

## Requirements

- Python 3.10 or newer to run the source code or build the executable
- No third-party runtime packages

## Input format

The CSV header must contain the student ID and name, plus five subject columns:

```csv
Student_ID,Student_Name,Mathematics,English,Computer_Science,Biology,Physics
```

Each of the five scores must be a number from 0 through 100. Student ID and name must not be blank. The analyzer uses all five scores to calculate each total and average. See `students.csv` for five sample student records.

## Run the program

From this folder, run:

```text
python main.py students.csv
```

To choose a different processed CSV path:

```text
python main.py students.csv --output output/results.csv
```

The program creates the selected results CSV and a `class_summary.txt` file alongside it. Without `--output`, it creates `results.csv` and `class_summary.txt` in the current folder. On Windows, `run.bat` runs the sample input and pauses so the result or any error remains visible.

The standalone Windows executable is `dist\StudentPerformanceAnalyzer.exe`. From the project folder, run it with a CSV path:

```text
dist\StudentPerformanceAnalyzer.exe students.csv
```

The executable was built with PyInstaller 6.22.3 and tested on this development computer with valid sample data and a missing-file input. It has not yet been tested on a separate Windows computer without Python installed.

To rebuild it on Windows, install the build tool and run PyInstaller from this folder:

```text
py -m pip install pyinstaller
py -m PyInstaller --onefile --console --name StudentPerformanceAnalyzer main.py
```

Grades use the assignment's boundaries: A at 70 or above, B at 60, C at 50, D at 45, and F below 45. A student passes with an average of at least 45. Averages in the CSV and class summary are shown to two decimal places.

## Run the tests

```text
python -m unittest -v
```

The tests use Python's built-in `unittest` framework and temporary files; they do not need extra packages or alter the sample output files.

## Verification recorded

- `python -m unittest -v` — 14 tests passed.
- `python main.py students.csv` — processed 5 students and generated `results.csv` and `class_summary.txt` successfully.
- `dist\StudentPerformanceAnalyzer.exe students.csv` — processed 5 students successfully.
- Running the executable with a missing input file — displayed a clear error and returned exit code 1.

## Project documentation

- `flowchart.png` shows the program's input, validation, processing, and output steps.
- The Development Document is submitted separately through Turnitin.
