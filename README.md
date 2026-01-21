# Data Explorer

A standalone HTML tool for exploring CSV and JSON data. No installation required - just open in a browser.

## How to Run

**Simply open `index.html` in any modern web browser** (Chrome, Firefox, Safari, Edge).

```bash
# Option 1: Double-click index.html in your file manager

# Option 2: Open from command line
open index.html        # macOS
xdg-open index.html    # Linux
start index.html       # Windows
```

## Features

### Data Loading
- Drag and drop CSV or JSON files
- Click to browse and select files
- Automatic type detection (numbers, strings)

### View Data
- Sortable columns (click headers)
- Search across all columns
- Configurable row display (25, 50, 100, 500, all)

### Filter & Subset
- Multiple filter conditions
- Operators: equals, not equals, contains, greater/less than, empty/not empty
- Create permanent subsets from filtered data

### Statistics
For each column:
- **Numeric**: count, mean, median, std dev, min, max, Q1, Q3, sum
- **Categorical**: count, unique values, top value

### Visualizations
- Bar charts
- Line charts
- Scatter plots
- Histograms
- Box plots
- Pie charts
- Color-coded grouping

### Export
- Export filtered data as CSV
- Export filtered data as JSON
