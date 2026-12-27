@echo off
REM Switch to the project folder so the program and sample CSV are found.
cd /d "%~dp0"
REM Run the analyzer with the sample student records.
python main.py students.csv
REM Keep the window open so the success message or error can be read.
pause
