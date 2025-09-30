from flask import Flask, render_template, request, redirect, url_for, jsonify
import pandas as pd
import json
from datetime import datetime
import os
import ast
import re
from collections import defaultdict

app = Flask(__name__)

# Global variables to store data
test_data = []
topic_options = {'aptitude': [], 'reasoning': [], 'english': []}
resources = []

def load_topic_files():
    """Load topic options from CSV files"""
    global topic_options
    
    try:
        # Load aptitude topics
        if os.path.exists('aptitude_df.csv'):
            aptitude_df = pd.read_csv('aptitude_df.csv')
            topic_options['aptitude'] = aptitude_df['Aptitude_Topics'].dropna().tolist()
        
        # Load reasoning topics
        if os.path.exists('reasoning_df.csv'):
            reasoning_df = pd.read_csv('reasoning_df.csv')
            topic_options['reasoning'] = reasoning_df['Reasoning_Topics'].dropna().tolist()
        
        # Load english topics
        if os.path.exists('english_df.csv'):
            english_df = pd.read_csv('english_df.csv')
            topic_options['english'] = english_df['English_Topics'].dropna().tolist()
            
        print("Topic files loaded successfully!")
        print(f"Aptitude topics: {len(topic_options['aptitude'])}")
        print(f"Reasoning topics: {len(topic_options['reasoning'])}")
        print(f"English topics: {len(topic_options['english'])}")
        
    except Exception as e:
        print(f"Error loading topic files: {e}")
        # Fallback to default topics if files not found
        topic_options = {
            'aptitude': ['Percentages', 'Simplification', 'Boats and streams', 'Time and Work'],
            'reasoning': ['seating arrangement', 'syllogisms', 'puzzles', 'coding-decoding'],
            'english': ['reading comprehension', 'Swaping', 'para jumbeled', 'grammar']
        }

def parse_topics_from_string(topic_string):
    """Parse topics from bracketed string format like ['topic1', 'topic2']"""
    if pd.isna(topic_string) or topic_string == '' or topic_string == '[]':
        return []
    
    try:
        # Handle string representation of list
        if isinstance(topic_string, str):
            # Remove any extra characters and parse
            topic_string = topic_string.strip()
            if topic_string.startswith('[') and topic_string.endswith(']'):
                # Use ast.literal_eval for safe parsing
                return ast.literal_eval(topic_string)
            else:
                # Split by comma if it's a simple comma-separated string
                return [topic.strip().strip("'\"") for topic in topic_string.split(',') if topic.strip()]
        return []
    except:
        # Fallback: try to extract topics using regex
        try:
            topics = re.findall(r"'([^']*)'", str(topic_string))
            return topics if topics else []
        except:
            return []

def load_main_dataset():
    """Load main test dataset from CSV"""
    global test_data
    
    try:
        if os.path.exists('pro_track_dataset.csv'):
            df = pd.read_csv('pro_track_dataset.csv')
            
            test_data = []
            for _, row in df.iterrows():
                # Parse the not attempted topics from bracketed strings
                aptitude_not_attempted = parse_topics_from_string(row.get('aptitude_not_attempted', '[]'))
                reasoning_not_attempted = parse_topics_from_string(row.get('reasoning_not_attempted', '[]'))
                english_not_attempted = parse_topics_from_string(row.get('english_not_attempted', '[]'))
                
                test_record = {
                    'test_name': row.get('test_name', f"Test {len(test_data) + 1}"),
                    'aptitude_marks': int(row.get('aptitude_marks', 0)),
                    'aptitude_not_attempted': aptitude_not_attempted,
                    'reasoning_marks': int(row.get('reasoning_marks', 0)),
                    'reasoning_not_attempted': reasoning_not_attempted,
                    'english_marks': int(row.get('english_marks', 0)),
                    'english_not_attempted': english_not_attempted,
                    'total_marks': int(row.get('total_marks', 0)),
                    'test_date': row.get('test_date', datetime.now().strftime('%Y-%m-%d')),
                    'note': row.get('note', '')
                }
                test_data.append(test_record)
            
            print(f"Loaded {len(test_data)} test records from pro_track_dataset.csv")
            
        else:
            print("pro_track_dataset.csv not found, using sample data")
            # Create sample data if file doesn't exist
            test_data = [
                {
                    'test_name': 'sbi_clk_1',
                    'aptitude_marks': 75,
                    'aptitude_not_attempted': ['Percentages'],
                    'reasoning_marks': 68,
                    'reasoning_not_attempted': ['seating arrangement'],
                    'english_marks': 82,
                    'english_not_attempted': ['reading comprehension'],
                    'total_marks': 225,
                    'test_date': '2024-01-15',
                    'note': 'Sample test data'
                },
                {
                    'test_name': 'sbi_clk_2',
                    'aptitude_marks': 80,
                    'aptitude_not_attempted': ['Boats and streams'],
                    'reasoning_marks': 72,
                    'reasoning_not_attempted': ['syllogisms'],
                    'english_marks': 78,
                    'english_not_attempted': ['para jumbeled'],
                    'total_marks': 230,
                    'test_date': '2024-01-22',
                    'note': 'Improvement noted'
                },
                {
                    'test_name': 'ibps_po_1',
                    'aptitude_marks': 85,
                    'aptitude_not_attempted': [],
                    'reasoning_marks': 76,
                    'reasoning_not_attempted': ['puzzles'],
                    'english_marks': 88,
                    'english_not_attempted': [],
                    'total_marks': 249,
                    'test_date': '2024-01-29',
                    'note': 'Excellent progress'
                }
            ]
            
    except Exception as e:
        print(f"Error loading main dataset: {e}")
        test_data = []

def load_resources():
    """Load resources from CSV file"""
    global resources
    
    try:
        if os.path.exists('resources.csv'):
            df = pd.read_csv('resources.csv')
            resources = df.to_dict('records')
            print(f"Loaded {len(resources)} resources")
        else:
            resources = []
            print("resources.csv not found, starting with empty resources")
    except Exception as e:
        print(f"Error loading resources: {e}")
        resources = []

def save_resources():
    """Save resources to CSV file"""
    try:
        df = pd.DataFrame(resources)
        df.to_csv('resources.csv', index=False)
        print("Resources saved successfully")
    except Exception as e:
        print(f"Error saving resources: {e}")

def get_test_keywords():
    """Extract unique keywords from test names for filtering"""
    keywords = set()
    for test in test_data:
        test_name = test['test_name'].lower()
        # Extract keywords by splitting on common separators
        parts = re.split(r'[_\-\s]+', test_name)
        if len(parts) >= 2:
            # Combine first few parts as keyword (e.g., sbi_clk from sbi_clk_1)
            keyword = '_'.join(parts[:2])
            keywords.add(keyword)
        elif len(parts) == 1 and parts[0]:
            keywords.add(parts[0])
    
    return sorted(list(keywords))

def filter_tests_by_keyword(keyword):
    """Filter tests that match the keyword pattern"""
    if not keyword or keyword == 'all':
        return test_data
    
    filtered_tests = []
    keyword_lower = keyword.lower()
    
    for test in test_data:
        test_name_lower = test['test_name'].lower()
        if test_name_lower.startswith(keyword_lower):
            filtered_tests.append(test)
    
    return filtered_tests

def save_to_csv():
    """Save current test_data back to CSV file"""
    try:
        # Convert test_data to DataFrame
        df_data = []
        for test in test_data:
            df_data.append({
                'test_name': test['test_name'],
                'aptitude_marks': test['aptitude_marks'],
                'aptitude_not_attempted': str(test['aptitude_not_attempted']),
                'reasoning_marks': test['reasoning_marks'],
                'reasoning_not_attempted': str(test['reasoning_not_attempted']),
                'english_marks': test['english_marks'],
                'english_not_attempted': str(test['english_not_attempted']),
                'total_marks': test['total_marks'],
                'test_date': test['test_date'],
                'note': test['note']
            })
        
        df = pd.DataFrame(df_data)
        df.to_csv('pro_track_dataset.csv', index=False)
        print("Data saved to pro_track_dataset.csv")
        
    except Exception as e:
        print(f"Error saving to CSV: {e}")

# Load data on startup
load_topic_files()
load_main_dataset()
load_resources()

@app.route('/')
def home():
    keywords = get_test_keywords()
    return render_template('home.html', test_data=test_data, keywords=keywords)

@app.route('/form')
def form():
    return render_template('form.html', topic_options=topic_options)

@app.route('/submit_test', methods=['POST'])
def submit_test():
    try:
        new_test = {
            'test_name': request.form['test_name'],
            'aptitude_marks': int(request.form['aptitude_marks']),
            'aptitude_not_attempted': request.form.getlist('aptitude_not_attempted'),
            'reasoning_marks': int(request.form['reasoning_marks']),
            'reasoning_not_attempted': request.form.getlist('reasoning_not_attempted'),
            'english_marks': int(request.form['english_marks']),
            'english_not_attempted': request.form.getlist('english_not_attempted'),
            'total_marks': int(request.form['aptitude_marks']) + int(request.form['reasoning_marks']) + int(request.form['english_marks']),
            'test_date': request.form['test_date'],
            'note': request.form['note']
        }
        
        test_data.append(new_test)
        save_to_csv()  # Save to CSV after adding new test
        
        return redirect(url_for('home'))
        
    except Exception as e:
        print(f"Error submitting test: {e}")
        return redirect(url_for('form'))

@app.route('/api/chart_data')
def chart_data():
    try:
        keyword = request.args.get('keyword', 'all')
        filtered_tests = filter_tests_by_keyword(keyword)
        
        # Prepare data for Chart.js
        chart_data = {
            'labels': [test['test_name'] for test in filtered_tests],
            'datasets': [
                {
                    'label': 'Aptitude Marks',
                    'data': [test['aptitude_marks'] for test in filtered_tests],
                    'borderColor': 'rgb(255, 99, 132)',
                    'backgroundColor': 'rgba(255, 99, 132, 0.2)',
                    'tension': 0.1
                },
                {
                    'label': 'Reasoning Marks',
                    'data': [test['reasoning_marks'] for test in filtered_tests],
                    'borderColor': 'rgb(54, 162, 235)',
                    'backgroundColor': 'rgba(54, 162, 235, 0.2)',
                    'tension': 0.1,
                    'borderDash': [5, 5]
                },
                {
                    'label': 'English Marks',
                    'data': [test['english_marks'] for test in filtered_tests],
                    'borderColor': 'rgb(255, 205, 86)',
                    'backgroundColor': 'rgba(255, 205, 86, 0.2)',
                    'tension': 0.1,
                    'pointStyle': 'circle'
                },
                {
                    'label': 'Total Marks',
                    'data': [test['total_marks'] for test in filtered_tests],
                    'borderColor': 'rgb(75, 192, 192)',
                    'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                    'tension': 0.1
                }
            ]
        }
        return jsonify(chart_data)
    
    except Exception as e:
        print(f"Error generating chart data: {e}")
        return jsonify({'labels': [], 'datasets': []})

@app.route('/test_notes')
def test_notes():
    return render_template('test_notes.html', test_data=test_data)

@app.route('/reload_data')
def reload_data():
    """Endpoint to reload data from CSV files"""
    load_topic_files()
    load_main_dataset()
    load_resources()
    return redirect(url_for('home'))

@app.route('/resources')
def resources_page():
    return render_template('resources.html', resources=resources)

@app.route('/add_resource', methods=['POST'])
def add_resource():
    try:
        new_resource = {
            'title': request.form['title'],
            'url': request.form['url'],
            'category': request.form['category'],
            'description': request.form.get('description', ''),
            'date_added': datetime.now().strftime('%Y-%m-%d')
        }
        resources.append(new_resource)
        save_resources()
        return redirect(url_for('resources_page'))
    except Exception as e:
        print(f"Error adding resource: {e}")
        return redirect(url_for('resources_page'))

@app.route('/delete_resource/<int:index>')
def delete_resource(index):
    try:
        if 0 <= index < len(resources):
            resources.pop(index)
            save_resources()
    except Exception as e:
        print(f"Error deleting resource: {e}")
    return redirect(url_for('resources_page'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)