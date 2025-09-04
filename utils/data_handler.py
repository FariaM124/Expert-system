# Data processing
import os
import json
from datetime import datetime

# Path to store reports
REPORTS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'reports.json')

def save_report(report_data):
    """Save a diagnosis report."""
    try:
        # Create file if it doesn't exist
        if not os.path.exists(REPORTS_FILE):
            with open(REPORTS_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f)
        
        # Read existing reports
        with open(REPORTS_FILE, 'r', encoding='utf-8') as f:
            try:
                reports = json.load(f)
            except json.JSONDecodeError:
                reports = []
        
        # Add the new report
        reports.append(report_data)
        
        # Write back to the file
        with open(REPORTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(reports, f, indent=2)
            
        return True
    except Exception as e:
        print(f"Error saving report: {e}")
        return False

def get_reports(limit=None):
    """Get stored diagnosis reports."""
    try:
        if not os.path.exists(REPORTS_FILE):
            return []
            
        with open(REPORTS_FILE, 'r', encoding='utf-8') as f:
            try:
                reports = json.load(f)
            except json.JSONDecodeError:
                return []
        
        # Sort reports by date (newest first)
        reports.sort(key=lambda x: x.get('date', ''), reverse=True)
        
        if limit:
            return reports[:limit]
        return reports
    except Exception as e:
        print(f"Error retrieving reports: {e}")
        return []