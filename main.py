"""Student Performance Analyzer command-line application."""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


REQUIRED_COLUMNS = (
    "Student_ID",
    "Student_Name",
    "Mathematics",
    "English",
    "Computer_Science",
    "Biology",
    "Physics",
)
SCORE_COLUMNS = REQUIRED_COLUMNS[2:]
OUTPUT_COLUMNS = ("Total", "Average", "Grade", "Status")


class StudentDataError(ValueError):
    """Raised when student input is missing or invalid."""


@dataclass(frozen=True)
class StudentResult:
    """A validated student record and its calculated results."""

    student_id: str
    student_name: str
    scores: tuple[float, ...]
    total: float
    average: float
    grade: str
    status: str


def calculate_total(scores: Sequence[float]) -> float:
    """Return the sum of a student's subject scores."""
    return sum(scores)


def calculate_average(scores: Sequence[float]) -> float:
    """Return the arithmetic mean of one or more scores."""
    if not scores:
        raise ValueError("At least one score is required to calculate an average.")
    return calculate_total(scores) / len(scores)


def assign_grade(average: float) -> str:
    """Assign the project-defined grade for an average from 0 to 100."""
    if not 0 <= average <= 100:
        raise ValueError("Average must be between 0 and 100.")
    if average >= 70:
        return "A"
    if average >= 60:
        return "B"
    if average >= 50:
        return "C"
    if average >= 45:
        return "D"
    return "F"


def determine_status(average: float) -> str:
    """Return Pass for an average of at least 45; otherwise return Fail."""
    return "Pass" if average >= 45 else "Fail"


def _parse_score(value: str | None, field: str, row_number: int) -> float:
    if value is None or not value.strip():
        raise StudentDataError(f"Row {row_number}: '{field}' is missing or empty.")
    try:
        score = float(value)
    except ValueError as exc:
        raise StudentDataError(
            f"Row {row_number}: '{field}' must be a number; received {value!r}."
        ) from exc
    if not 0 <= score <= 100:
        raise StudentDataError(
            f"Row {row_number}: '{field}' must be between 0 and 100; received {value!r}."
        )
    return score


def process_student_data(input_path: str | Path) -> tuple[list[dict[str, str]], list[StudentResult]]:
    """Read, validate, and calculate every record in a CSV file."""
    source = Path(input_path)
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                raise StudentDataError(f"Input file '{source}' is empty or has no header row.")

            missing_columns = [column for column in REQUIRED_COLUMNS if column not in reader.fieldnames]
            if missing_columns:
                raise StudentDataError(
                    "Input CSV is missing required column(s): " + ", ".join(missing_columns) + "."
                )

            original_columns = list(reader.fieldnames)
            output_rows: list[dict[str, str]] = []
            results: list[StudentResult] = []

            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise StudentDataError(
                        f"Row {row_number}: found more values than the header contains."
                    )
                student_id = (row.get("Student_ID") or "").strip()
                student_name = (row.get("Student_Name") or "").strip()
                if not student_id:
                    raise StudentDataError(f"Row {row_number}: 'Student_ID' is missing or empty.")
                if not student_name:
                    raise StudentDataError(f"Row {row_number}: 'Student_Name' is missing or empty.")

                scores = tuple(_parse_score(row.get(field), field, row_number) for field in SCORE_COLUMNS)
                total = calculate_total(scores)
                average = calculate_average(scores)
                result = StudentResult(
                    student_id=student_id,
                    student_name=student_name,
                    scores=scores,
                    total=total,
                    average=average,
                    grade=assign_grade(average),
                    status=determine_status(average),
                )
                results.append(result)

                output_row = {column: (row.get(column) or "").strip() for column in original_columns}
                output_row.update(
                    {
                        "Total": _format_number(total),
                        "Average": f"{average:.2f}",
                        "Grade": result.grade,
                        "Status": result.status,
                    }
                )
                output_rows.append(output_row)

    except FileNotFoundError as exc:
        raise StudentDataError(f"Input file not found: '{source}'. Check the path and try again.") from exc
    except PermissionError as exc:
        raise StudentDataError(f"Cannot read input file '{source}': permission was denied.") from exc
    except UnicodeDecodeError as exc:
        raise StudentDataError(f"Input file '{source}' is not valid UTF-8 text.") from exc
    except csv.Error as exc:
        raise StudentDataError(f"Could not read input CSV '{source}': {exc}") from exc

    if not results:
        raise StudentDataError(f"Input file '{source}' contains a header but no student records.")
    return output_rows, results


def _format_number(value: float) -> str:
    """Avoid a decimal suffix for whole-number totals."""
    return str(int(value)) if value.is_integer() else f"{value:.2f}"


def generate_report(results: Sequence[StudentResult]) -> str:
    """Build a plain-text summary from processed student records."""
    if not results:
        raise ValueError("At least one student result is required to generate a report.")
    averages = [student.average for student in results]
    passed = sum(student.status == "Pass" for student in results)
    return "\n".join(
        (
            "Student Performance Class Summary",
            "===================================",
            f"Students processed: {len(results)}",
            f"Class average: {sum(averages) / len(averages):.2f}",
            f"Highest student average: {max(averages):.2f}",
            f"Lowest student average: {min(averages):.2f}",
            f"Passed: {passed}",
            f"Failed: {len(results) - passed}",
            "",
        )
    )


def write_outputs(
    output_rows: Sequence[dict[str, str]],
    results: Sequence[StudentResult],
    output_path: str | Path,
) -> Path:
    """Write the processed CSV and its companion class summary."""
    destination = Path(output_path)
    summary_path = destination.with_name("class_summary.txt")
    fieldnames = list(output_rows[0]) if output_rows else []
    if not fieldnames:
        raise ValueError("No processed student records were supplied for output.")
    fieldnames.extend(column for column in OUTPUT_COLUMNS if column not in fieldnames)

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(output_rows)
        summary_path.write_text(generate_report(results), encoding="utf-8")
    except (OSError, csv.Error) as exc:
        raise StudentDataError(f"Could not write output files: {exc}") from exc
    return summary_path


def main(argv: Sequence[str] | None = None) -> int:
    """Parse command-line arguments and run the analyzer."""
    parser = argparse.ArgumentParser(
        description="Calculate student totals, averages, grades, and a class summary from a CSV file."
    )
    parser.add_argument("input_csv", help="path to the input student CSV file")
    parser.add_argument(
        "-o",
        "--output",
        default="results.csv",
        help="path for the processed CSV (default: results.csv)",
    )
    args = parser.parse_args(argv)

    try:
        output_rows, results = process_student_data(args.input_csv)
        summary_path = write_outputs(output_rows, results, args.output)
    except StudentDataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Processed {len(results)} student(s) successfully.")
    print(f"Results CSV: {Path(args.output)}")
    print(f"Class summary: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
