"""Automated tests for the Student Performance Analyzer."""

import csv
import tempfile
import unittest
from pathlib import Path

from main import (
    StudentDataError,
    assign_grade,
    calculate_average,
    calculate_total,
    determine_status,
    main,
    process_student_data,
)


HEADER = "Student_ID,Student_Name,Mathematics,English,Computer_Science,Biology,Physics\n"


class CalculationTests(unittest.TestCase):
    def test_total_and_average(self):
        scores = (75.0, 80.0, 90.0, 70.0, 85.0)
        self.assertEqual(calculate_total(scores), 400)
        self.assertAlmostEqual(calculate_average(scores), 80)

    def test_grade_boundaries(self):
        cases = ((44.99, "F"), (45, "D"), (49.99, "D"), (50, "C"),
                 (59.99, "C"), (60, "B"), (69.99, "B"), (70, "A"), (100, "A"))
        for average, expected in cases:
            with self.subTest(average=average):
                self.assertEqual(assign_grade(average), expected)

    def test_pass_boundary(self):
        self.assertEqual(determine_status(45), "Pass")
        self.assertEqual(determine_status(44.99), "Fail")


class InputTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)

    def write_csv(self, name, contents):
        path = self.directory / name
        path.write_text(contents, encoding="utf-8")
        return path

    def test_processes_multiple_students(self):
        path = self.write_csv(
            "students.csv",
            HEADER + "ST001,John,75,80,90,70,85\nST002,Mary,40,45,50,40,50\n",
        )
        rows, students = process_student_data(path)
        self.assertEqual(len(students), 2)
        self.assertEqual(len(students[0].scores), 5)
        self.assertEqual(rows[0]["Total"], "400")
        self.assertEqual(rows[0]["Average"], "80.00")
        self.assertEqual(rows[0]["Grade"], "A")
        self.assertEqual(rows[1]["Status"], "Pass")

    def test_missing_file(self):
        with self.assertRaisesRegex(StudentDataError, "Input file not found"):
            process_student_data(self.directory / "missing.csv")

    def test_empty_file(self):
        path = self.write_csv("empty.csv", "")
        with self.assertRaisesRegex(StudentDataError, "empty or has no header"):
            process_student_data(path)

    def test_header_without_records(self):
        path = self.write_csv("no_rows.csv", HEADER)
        with self.assertRaisesRegex(StudentDataError, "no student records"):
            process_student_data(path)

    def test_missing_required_column(self):
        path = self.write_csv(
            "missing_column.csv",
            "Student_ID,Student_Name,Mathematics,English,Computer_Science,Biology\n",
        )
        with self.assertRaisesRegex(StudentDataError, "Physics"):
            process_student_data(path)

    def test_non_numeric_score_reports_row_and_field(self):
        path = self.write_csv("bad_score.csv", HEADER + "ST001,John,75,abc,90,70,85\n")
        with self.assertRaisesRegex(StudentDataError, "Row 2: 'English' must be a number"):
            process_student_data(path)

    def test_out_of_range_scores_are_rejected(self):
        for value in ("-1", "100.01"):
            with self.subTest(value=value):
                path = self.write_csv(
                    "range.csv", HEADER + f"ST001,John,{value},80,90,70,85\n"
                )
                with self.assertRaisesRegex(StudentDataError, "between 0 and 100"):
                    process_student_data(path)

    def test_missing_student_detail_is_rejected(self):
        path = self.write_csv("missing_name.csv", HEADER + "ST001, ,75,80,90,70,85\n")
        with self.assertRaisesRegex(StudentDataError, "Student_Name.*missing or empty"):
            process_student_data(path)

    def test_missing_score_is_rejected(self):
        path = self.write_csv("missing_score.csv", HEADER + "ST001,John,75,,90,70,85\n")
        with self.assertRaisesRegex(StudentDataError, "English.*missing or empty"):
            process_student_data(path)


class OutputTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)

    def test_cli_writes_csv_and_summary(self):
        source = self.directory / "students.csv"
        source.write_text(
            HEADER + "ST001,John,75,80,90,70,85\nST002,Mary,40,45,50,40,50\n",
            encoding="utf-8",
        )
        destination = self.directory / "out" / "results.csv"
        exit_code = main([str(source), "--output", str(destination)])
        self.assertEqual(exit_code, 0)
        with destination.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Average"], "80.00")
        summary = destination.with_name("class_summary.txt").read_text(encoding="utf-8")
        self.assertIn("Students processed: 2", summary)
        self.assertIn("Passed: 2", summary)
        self.assertIn("Failed: 0", summary)

    def test_cli_returns_error_for_missing_input(self):
        self.assertEqual(main([str(self.directory / "missing.csv")]), 1)


if __name__ == "__main__":
    unittest.main()
