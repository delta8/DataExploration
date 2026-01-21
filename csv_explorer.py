#!/usr/bin/env python3
"""
CSV Explorer - A freestanding tool for exploring and analyzing CSV data.

Usage:
    python csv_explorer.py <csv_file> [command] [options]

Commands:
    info        Show basic information about the CSV
    head        Show first N rows (default: 10)
    tail        Show last N rows (default: 10)
    stats       Show statistical summary
    columns     List all columns with their types
    unique      Show unique values for a column
    missing     Analyze missing values
    filter      Filter rows based on conditions
    search      Search for values in the data
    describe    Full descriptive analysis
"""

import argparse
import csv
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


class CSVExplorer:
    """A class for exploring and analyzing CSV data."""

    def __init__(self, filepath: str):
        """Initialize the explorer with a CSV file path."""
        self.filepath = Path(filepath)
        self.data: list[dict[str, str]] = []
        self.headers: list[str] = []
        self.row_count: int = 0
        self._load_data()

    def _load_data(self) -> None:
        """Load CSV data from file."""
        if not self.filepath.exists():
            raise FileNotFoundError(f"File not found: {self.filepath}")

        with open(self.filepath, "r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            self.headers = reader.fieldnames or []
            self.data = list(reader)
            self.row_count = len(self.data)

    def info(self) -> str:
        """Return basic information about the CSV file."""
        file_size = self.filepath.stat().st_size
        size_str = self._format_size(file_size)

        lines = [
            f"File: {self.filepath.name}",
            f"Path: {self.filepath.absolute()}",
            f"Size: {size_str}",
            f"Rows: {self.row_count:,}",
            f"Columns: {len(self.headers)}",
            "",
            "Column Names:",
        ]
        for i, col in enumerate(self.headers, 1):
            lines.append(f"  {i:3}. {col}")

        return "\n".join(lines)

    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def head(self, n: int = 10) -> str:
        """Return the first N rows as a formatted table."""
        rows = self.data[:n]
        return self._format_table(rows, f"First {min(n, len(rows))} rows")

    def tail(self, n: int = 10) -> str:
        """Return the last N rows as a formatted table."""
        rows = self.data[-n:]
        return self._format_table(rows, f"Last {min(n, len(rows))} rows")

    def _format_table(self, rows: list[dict], title: str = "") -> str:
        """Format rows as an ASCII table."""
        if not rows:
            return "No data to display"

        # Calculate column widths
        widths = {col: len(col) for col in self.headers}
        for row in rows:
            for col in self.headers:
                val = str(row.get(col, ""))
                widths[col] = max(widths[col], min(len(val), 50))

        # Build table
        lines = []
        if title:
            lines.append(f"\n{title}:")
            lines.append("-" * 60)

        # Header
        header_row = " | ".join(col[:widths[col]].ljust(widths[col]) for col in self.headers)
        lines.append(header_row)
        lines.append("-" * len(header_row))

        # Data rows
        for row in rows:
            row_str = " | ".join(
                str(row.get(col, ""))[:widths[col]].ljust(widths[col])
                for col in self.headers
            )
            lines.append(row_str)

        return "\n".join(lines)

    def columns(self) -> str:
        """Return detailed column information including inferred types."""
        lines = ["Column Analysis:", "-" * 60]

        for col in self.headers:
            values = [row.get(col, "") for row in self.data]
            non_empty = [v for v in values if v]
            inferred_type = self._infer_type(non_empty[:100])  # Sample for speed
            null_count = len(values) - len(non_empty)
            null_pct = (null_count / len(values) * 100) if values else 0

            lines.append(f"\n{col}:")
            lines.append(f"  Type: {inferred_type}")
            lines.append(f"  Non-null: {len(non_empty):,} ({100 - null_pct:.1f}%)")
            lines.append(f"  Null/Empty: {null_count:,} ({null_pct:.1f}%)")

        return "\n".join(lines)

    def _infer_type(self, values: list[str]) -> str:
        """Infer the data type of a column from sample values."""
        if not values:
            return "unknown"

        int_count = 0
        float_count = 0
        date_count = 0
        bool_count = 0

        for val in values:
            val = val.strip()
            if val.lower() in ("true", "false", "yes", "no", "1", "0"):
                bool_count += 1
            if self._is_int(val):
                int_count += 1
            elif self._is_float(val):
                float_count += 1
            if self._is_date(val):
                date_count += 1

        total = len(values)
        threshold = 0.8

        if date_count / total >= threshold:
            return "date"
        if int_count / total >= threshold:
            return "integer"
        if (int_count + float_count) / total >= threshold:
            return "float"
        if bool_count / total >= threshold:
            return "boolean"
        return "string"

    def _is_int(self, val: str) -> bool:
        """Check if value is an integer."""
        try:
            int(val)
            return True
        except ValueError:
            return False

    def _is_float(self, val: str) -> bool:
        """Check if value is a float."""
        try:
            float(val)
            return True
        except ValueError:
            return False

    def _is_date(self, val: str) -> bool:
        """Check if value looks like a date."""
        date_formats = [
            "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y",
            "%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M:%S",
            "%Y/%m/%d", "%d-%m-%Y"
        ]
        for fmt in date_formats:
            try:
                datetime.strptime(val, fmt)
                return True
            except ValueError:
                continue
        return False

    def stats(self, column: str | None = None) -> str:
        """Return statistical summary for numeric columns."""
        lines = ["Statistical Summary:", "-" * 60]

        cols_to_analyze = [column] if column else self.headers

        for col in cols_to_analyze:
            if col not in self.headers:
                lines.append(f"\nColumn '{col}' not found")
                continue

            values = [row.get(col, "") for row in self.data]
            numeric_values = []
            for v in values:
                try:
                    numeric_values.append(float(v))
                except (ValueError, TypeError):
                    pass

            if not numeric_values:
                lines.append(f"\n{col}: No numeric values")
                continue

            numeric_values.sort()
            n = len(numeric_values)
            total = sum(numeric_values)
            mean = total / n
            variance = sum((x - mean) ** 2 for x in numeric_values) / n
            std = variance ** 0.5

            lines.append(f"\n{col}:")
            lines.append(f"  Count:  {n:,}")
            lines.append(f"  Min:    {min(numeric_values):,.2f}")
            lines.append(f"  Max:    {max(numeric_values):,.2f}")
            lines.append(f"  Mean:   {mean:,.2f}")
            lines.append(f"  Std:    {std:,.2f}")
            lines.append(f"  Sum:    {total:,.2f}")

            # Percentiles
            p25 = numeric_values[int(n * 0.25)]
            p50 = numeric_values[int(n * 0.50)]
            p75 = numeric_values[int(n * 0.75)]
            lines.append(f"  25%:    {p25:,.2f}")
            lines.append(f"  50%:    {p50:,.2f}")
            lines.append(f"  75%:    {p75:,.2f}")

        return "\n".join(lines)

    def unique(self, column: str, limit: int = 20) -> str:
        """Return unique values and their counts for a column."""
        if column not in self.headers:
            return f"Column '{column}' not found"

        values = [row.get(column, "") for row in self.data]
        counter = Counter(values)
        total_unique = len(counter)

        lines = [
            f"Unique values in '{column}':",
            f"Total unique: {total_unique:,}",
            "-" * 60,
        ]

        for val, count in counter.most_common(limit):
            pct = count / len(values) * 100
            display_val = val if val else "(empty)"
            lines.append(f"  {display_val[:40]:<40} {count:>8,} ({pct:5.1f}%)")

        if total_unique > limit:
            lines.append(f"\n  ... and {total_unique - limit:,} more unique values")

        return "\n".join(lines)

    def missing(self) -> str:
        """Analyze missing values across all columns."""
        lines = ["Missing Value Analysis:", "-" * 60]

        total_cells = self.row_count * len(self.headers)
        total_missing = 0

        for col in self.headers:
            missing_count = sum(1 for row in self.data if not row.get(col, "").strip())
            total_missing += missing_count
            pct = missing_count / self.row_count * 100 if self.row_count else 0

            bar_len = int(pct / 2)
            bar = "#" * bar_len + "-" * (50 - bar_len)

            lines.append(f"{col[:30]:<30} {missing_count:>8,} ({pct:5.1f}%) [{bar}]")

        overall_pct = total_missing / total_cells * 100 if total_cells else 0
        lines.append("-" * 60)
        lines.append(f"Total missing: {total_missing:,} / {total_cells:,} ({overall_pct:.1f}%)")

        return "\n".join(lines)

    def filter_data(self, column: str, operator: str, value: str) -> str:
        """Filter rows based on a condition."""
        if column not in self.headers:
            return f"Column '{column}' not found"

        operators = {
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b,
            ">": lambda a, b: float(a) > float(b),
            "<": lambda a, b: float(a) < float(b),
            ">=": lambda a, b: float(a) >= float(b),
            "<=": lambda a, b: float(a) <= float(b),
            "contains": lambda a, b: b.lower() in a.lower(),
            "startswith": lambda a, b: a.lower().startswith(b.lower()),
            "endswith": lambda a, b: a.lower().endswith(b.lower()),
        }

        if operator not in operators:
            return f"Unknown operator '{operator}'. Available: {', '.join(operators.keys())}"

        op_func = operators[operator]
        filtered = []

        for row in self.data:
            try:
                if op_func(row.get(column, ""), value):
                    filtered.append(row)
            except (ValueError, TypeError):
                pass

        result = [f"Filter: {column} {operator} {value}", f"Matched: {len(filtered):,} rows", ""]
        if filtered:
            result.append(self._format_table(filtered[:20], "Results (max 20 shown)"))

        return "\n".join(result)

    def search(self, query: str, column: str | None = None) -> str:
        """Search for a value across columns."""
        matches = []
        query_lower = query.lower()

        cols_to_search = [column] if column else self.headers

        for i, row in enumerate(self.data):
            for col in cols_to_search:
                if col in self.headers and query_lower in str(row.get(col, "")).lower():
                    matches.append((i + 1, col, row))
                    break

        lines = [
            f"Search: '{query}'" + (f" in column '{column}'" if column else ""),
            f"Found: {len(matches):,} matches",
            "-" * 60,
        ]

        for row_num, matched_col, row in matches[:20]:
            lines.append(f"Row {row_num} (matched in '{matched_col}'):")
            for col in self.headers:
                val = row.get(col, "")
                if query_lower in val.lower():
                    val = f">>> {val} <<<"
                lines.append(f"  {col}: {val[:60]}")
            lines.append("")

        if len(matches) > 20:
            lines.append(f"... and {len(matches) - 20:,} more matches")

        return "\n".join(lines)

    def describe(self) -> str:
        """Return a full descriptive analysis."""
        sections = [
            self.info(),
            "",
            "=" * 60,
            "",
            self.columns(),
            "",
            "=" * 60,
            "",
            self.missing(),
            "",
            "=" * 60,
            "",
            self.stats(),
            "",
            "=" * 60,
            "",
            self.head(5),
        ]
        return "\n".join(sections)


def create_sample_csv(filepath: str) -> None:
    """Create a sample CSV file for testing."""
    sample_data = [
        ["name", "age", "city", "salary", "joined_date", "active"],
        ["Alice", "28", "New York", "75000", "2020-01-15", "true"],
        ["Bob", "35", "San Francisco", "92000", "2019-06-20", "true"],
        ["Charlie", "42", "Chicago", "68000", "2018-03-10", "false"],
        ["Diana", "31", "Boston", "81000", "2021-09-05", "true"],
        ["Eve", "29", "", "77000", "2020-11-30", "true"],
        ["Frank", "45", "Seattle", "", "2017-02-28", "false"],
        ["Grace", "38", "Austin", "95000", "2019-08-15", "true"],
        ["Henry", "33", "Denver", "72000", "", "true"],
        ["Iris", "27", "Portland", "69000", "2022-04-01", "true"],
        ["Jack", "41", "Miami", "88000", "2018-12-20", "false"],
    ]

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(sample_data)

    print(f"Sample CSV created: {filepath}")


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="CSV Explorer - Analyze and explore CSV data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s data.csv info
  %(prog)s data.csv head -n 20
  %(prog)s data.csv stats --column price
  %(prog)s data.csv unique --column category
  %(prog)s data.csv filter --column age --operator ">" --value 30
  %(prog)s data.csv search --query "john"
  %(prog)s --sample sample.csv  # Create a sample CSV file
        """
    )

    parser.add_argument("file", nargs="?", help="Path to CSV file")
    parser.add_argument("--sample", metavar="FILE", help="Create a sample CSV file")

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Info command
    subparsers.add_parser("info", help="Show basic file information")

    # Head command
    head_parser = subparsers.add_parser("head", help="Show first N rows")
    head_parser.add_argument("-n", type=int, default=10, help="Number of rows")

    # Tail command
    tail_parser = subparsers.add_parser("tail", help="Show last N rows")
    tail_parser.add_argument("-n", type=int, default=10, help="Number of rows")

    # Columns command
    subparsers.add_parser("columns", help="Show column information")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show statistics")
    stats_parser.add_argument("--column", "-c", help="Specific column to analyze")

    # Unique command
    unique_parser = subparsers.add_parser("unique", help="Show unique values")
    unique_parser.add_argument("--column", "-c", required=True, help="Column to analyze")
    unique_parser.add_argument("--limit", "-l", type=int, default=20, help="Max values to show")

    # Missing command
    subparsers.add_parser("missing", help="Analyze missing values")

    # Filter command
    filter_parser = subparsers.add_parser("filter", help="Filter rows")
    filter_parser.add_argument("--column", "-c", required=True, help="Column to filter on")
    filter_parser.add_argument("--operator", "-o", required=True,
                               choices=["==", "!=", ">", "<", ">=", "<=", "contains", "startswith", "endswith"],
                               help="Comparison operator")
    filter_parser.add_argument("--value", "-v", required=True, help="Value to compare")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search for values")
    search_parser.add_argument("--query", "-q", required=True, help="Search query")
    search_parser.add_argument("--column", "-c", help="Limit search to column")

    # Describe command
    subparsers.add_parser("describe", help="Full descriptive analysis")

    args = parser.parse_args()

    # Handle sample creation
    if args.sample:
        create_sample_csv(args.sample)
        return

    # Require file for other commands
    if not args.file:
        parser.print_help()
        sys.exit(1)

    try:
        explorer = CSVExplorer(args.file)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error loading CSV: {e}", file=sys.stderr)
        sys.exit(1)

    # Execute command
    command = args.command or "info"

    if command == "info":
        print(explorer.info())
    elif command == "head":
        print(explorer.head(args.n))
    elif command == "tail":
        print(explorer.tail(args.n))
    elif command == "columns":
        print(explorer.columns())
    elif command == "stats":
        print(explorer.stats(args.column))
    elif command == "unique":
        print(explorer.unique(args.column, args.limit))
    elif command == "missing":
        print(explorer.missing())
    elif command == "filter":
        print(explorer.filter_data(args.column, args.operator, args.value))
    elif command == "search":
        print(explorer.search(args.query, args.column))
    elif command == "describe":
        print(explorer.describe())
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
