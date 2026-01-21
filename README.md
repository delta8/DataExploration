# DataExploration

A freestanding Python tool for exploring and analyzing CSV data from the command line.

## Features

- **Basic Info**: File size, row/column counts, column names
- **Data Preview**: View first/last N rows
- **Column Analysis**: Inferred data types, null counts
- **Statistics**: Min, max, mean, std, percentiles for numeric columns
- **Missing Values**: Visual analysis of missing data across columns
- **Filtering**: Filter rows with comparison operators
- **Search**: Find values across the dataset
- **Full Description**: Comprehensive analysis in one command

## Requirements

- Python 3.9+
- No external dependencies (uses only standard library)

## Usage

```bash
python csv_explorer.py <csv_file> <command> [options]
```

### Commands

| Command | Description |
|---------|-------------|
| `info` | Show basic file information (default) |
| `head` | Show first N rows |
| `tail` | Show last N rows |
| `columns` | Show column details with inferred types |
| `stats` | Statistical summary for numeric columns |
| `unique` | Show unique values for a column |
| `missing` | Analyze missing values |
| `filter` | Filter rows based on conditions |
| `search` | Search for values in the data |
| `describe` | Full descriptive analysis |

### Examples

```bash
# Basic file info
python csv_explorer.py data.csv info

# View first 20 rows
python csv_explorer.py data.csv head -n 20

# Statistics for a specific column
python csv_explorer.py data.csv stats --column price

# Unique values in a column
python csv_explorer.py data.csv unique --column category --limit 50

# Filter rows
python csv_explorer.py data.csv filter --column age --operator ">" --value 30

# Search for text
python csv_explorer.py data.csv search --query "john" --column name

# Full analysis
python csv_explorer.py data.csv describe

# Create a sample CSV for testing
python csv_explorer.py --sample sample.csv
```

### Filter Operators

| Operator | Description |
|----------|-------------|
| `==` | Equal to |
| `!=` | Not equal to |
| `>` | Greater than |
| `<` | Less than |
| `>=` | Greater than or equal |
| `<=` | Less than or equal |
| `contains` | Contains substring (case-insensitive) |
| `startswith` | Starts with (case-insensitive) |
| `endswith` | Ends with (case-insensitive) |
