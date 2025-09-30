# Pro Track - Test Performance Visualization

A Flask-based web application for tracking and visualizing test performance across multiple subjects (Aptitude, Reasoning, and English).

## Features

- 📊 **Interactive Charts**: Visualize performance trends with separate charts for subject-wise and total marks
- 🎯 **Test Filtering**: Filter tests by keywords (e.g., sbi_clk, ibps_po)
- 📝 **Test Management**: Submit new tests with detailed information
- 🔍 **Smart Search**: Search through test history with real-time filtering
- 📚 **Resources Manager**: Save and organize study materials and useful URLs
- 📱 **Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices

## Screenshots

![Home Dashboard](screenshots/dashboard.png)
![Test Form](screenshots/form.png)
![Test Notes](screenshots/notes.png)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/pro-track.git
cd pro-track
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and navigate to:
```
http://127.0.0.1:5000
```

## Project Structure

```
pro-track/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── .gitignore                 # Git ignore file
├── pro_track_dataset.csv      # Main test data
├── aptitude_df.csv            # Aptitude topics
├── reasoning_df.csv           # Reasoning topics
├── english_df.csv             # English topics
├── resources.csv              # Study resources
└── templates/                 # HTML templates
    ├── base.html              # Base template
    ├── home.html              # Dashboard page
    ├── form.html              # Test submission form
    ├── test_notes.html        # Test notes page
    └── resources.html         # Resources page
```

## Data Format

### Test Data CSV Format
```csv
test_name,aptitude_marks,aptitude_not_attempted,reasoning_marks,reasoning_not_attempted,english_marks,english_not_attempted,total_marks,test_date,note
sbi_clk_1,75,"['Percentages']",68,"['seating arrangement']",82,"['reading comprehension']",225,2024-01-15,Good performance
```

### Topic Files Format
Each topic file (aptitude_df.csv, reasoning_df.csv, english_df.csv) should have a single column with topic names.

## Usage

### Adding a New Test
1. Click the menu icon (☰) in the header
2. Select "Submit New Test"
3. Fill in the test details
4. Select topics that were not attempted
5. Click Submit

### Viewing Performance
- Use the keyword filter to view specific test series
- Charts automatically update based on the filter
- Subject-wise chart shows marks from 0-100
- Total marks chart shows marks from 0-300

### Managing Resources
1. Navigate to Resources from the menu
2. Click "Add New Resource"
3. Enter title, URL, category, and description
4. Resources are saved to resources.csv

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or suggestions, please open an issue on GitHub.

## Acknowledgments

- Chart.js for beautiful visualizations
- Flask framework for backend
- Pandas for data management