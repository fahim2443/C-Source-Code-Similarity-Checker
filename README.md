# C++ Source Code Similarity Checker

A professional tool for comparing C++ source code files using hash table-based keyword analysis and visual diff comparison. Similar to [diffchecker.com](https://www.diffchecker.com).

## Features

### Core Features
- **Hash Table Implementation**: Custom hash table with chaining for collision resolution
- **C++ Keyword Detection**: Tracks all C++ keywords (void, int, for, char, if, else, while, do, break, class, etc.)
- **Euclidean Distance Calculation**: Computes similarity using s = sqrt(Σ(xi1 - xi2)²)
- **Cosine Similarity**: Additional similarity metric for comparison
- **Visual Diff Comparison**: Side-by-side code comparison with syntax highlighting

### Advanced Features
- **User Identifier Analysis**: Detects and compares user-defined identifiers
- **Combined Similarity Score**: Weighted combination of keyword and identifier similarity
- **Configurable Analysis**: Choose between core keywords or all C++ keywords
- **Syntax Highlighting**: Full C++ syntax highlighting in code editors

### UI Features
- **Modern Dark Theme**: Professional VS Code-like dark theme
- **Side-by-Side Diff View**: Similar to diffchecker.com
- **Color-Coded Differences**: 
  - 🟢 Green: Added lines
  - 🔴 Red: Removed lines
  - 🟡 Yellow: Changed lines
- **Similarity Gauge**: Visual gauge showing similarity percentage
- **Keyword Frequency Table**: Detailed comparison of keyword usage
- **Vector Display**: Shows X1 and X2 frequency vectors

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. Navigate to the code directory:
```bash
cd "code"
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

## Usage

### Basic Usage

1. **Load Files**: 
   - Click "Load File" buttons or use File menu (Ctrl+1, Ctrl+2)
   - Or paste code directly into the editors

2. **Configure Options**:
   - Check "Use all C++ keywords" for comprehensive analysis
   - Check "Include user identifiers" for advanced comparison
   - Adjust identifier weight slider

3. **Compare**: Click the green "Compare Source Codes" button

4. **View Results**:
   - **Comparison View**: Side-by-side diff with highlighting
   - **Analysis Results**: Detailed metrics and tables

### Understanding Results

#### Distance (s)
- `s = 0`: Identical keyword usage (potential match)
- Small s: Similar programs
- Large s: Different programs

#### Similarity Percentage
- 95-100%: Nearly identical
- 80-94%: Very similar
- 60-79%: Moderately similar
- 40-59%: Somewhat different
- 20-39%: Quite different
- 0-19%: Very different

## Project Structure

```
code/
├── main.py              # Main GUI application
├── analyzer.py          # Source code analyzer
├── hash_table.py        # Hash table implementation
├── diff_engine.py       # Diff algorithm
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── test_samples/        # Sample C++ files for testing
    ├── sample1_bubble_sort.cpp
    ├── sample2_similar_sort.cpp
    ├── sample3_bst.cpp
    └── sample4_linked_list.cpp
```

## Algorithm Details

### Hash Table
- Uses polynomial rolling hash function
- Chaining for collision resolution
- Prime table size (97) for better distribution

### Similarity Calculation

1. **Extract Keywords**: Parse source code and count C++ keyword occurrences
2. **Build Vectors**: Create frequency vectors X1 and X2
3. **Calculate Distance**: s = √(Σ(x1ᵢ - x2ᵢ)²)
4. **Normalize**: Convert to percentage for easier interpretation

### Example
```
Keywords: void, int, for, char, if, else, while, do, break, class
Program 1: X1 = [4, 3, 0, 4, 3, 0, 7, 0, 0, 2]
Program 2: X2 = [4, 2, 0, 5, 4, 0, 5, 2, 0, 1]

Distance s = √((4-4)² + (3-2)² + (0-0)² + (4-5)² + (3-4)² + (0-0)² + (7-5)² + (0-2)² + (0-0)² + (2-1)²)
          = √(0 + 1 + 0 + 1 + 1 + 0 + 4 + 4 + 0 + 1)
          = √12
          ≈ 3.46
```

## Test Data

The `test_samples` folder contains four C++ programs for testing:

1. **sample1_bubble_sort.cpp**: Bubble sort implementation
2. **sample2_similar_sort.cpp**: Similar bubble sort (expect high similarity)
3. **sample3_bst.cpp**: Binary search tree (expect low similarity with sorting programs)
4. **sample4_linked_list.cpp**: Linked list implementation

### Expected Results
- Sample 1 vs Sample 2: High similarity (similar algorithm, different variable names)
- Sample 1 vs Sample 3: Low similarity (different algorithms)
- Sample 3 vs Sample 4: Moderate similarity (both use pointer-based data structures)

## Course Design Requirements Met

✅ Hash table for C++ keywords  
✅ Keyword frequency counting  
✅ Vector-based comparison (X1, X2)  
✅ Euclidean distance calculation  
✅ User identifier analysis (advanced)  
✅ Combined similarity metric (advanced)  
✅ Professional GUI interface  
✅ Side-by-side comparison view  
✅ Syntax highlighting  

## License

This project is created for educational purposes as part of a Course Design class.
