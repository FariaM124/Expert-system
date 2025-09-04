# Main Flask application

from flask import Flask, render_template, request, jsonify, session
import os
import json
from datetime import datetime
from utils.diagnosis import load_dataset, get_all_symptoms, diagnose_by_symptom, diagnose_by_disease
from utils.data_handler import save_report, get_reports

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Load the disease dataset
DATASET_PATH = os.path.join(os.path.dirname(__file__), 'data', 'realistic_disease_data_70.csv')
diseases = load_dataset(DATASET_PATH)
all_symptoms = get_all_symptoms(diseases)

@app.route('/')
def index():
    return render_template('index.html', symptoms=all_symptoms, diseases=sorted(diseases.keys()))

@app.route('/diagnose_by_symptoms', methods=['POST'])
def diagnose_by_symptoms_route():
    selected_symptoms = request.form.getlist('symptoms')
    
    if not selected_symptoms:
        return render_template('diagnosis.html', error="Please select at least one symptom")
    
    results = diagnose_by_symptom(diseases, selected_symptoms)
    
    if results:
        # Save the diagnosis report
        report_data = {
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'method': 'Symptoms-based',
            'input': selected_symptoms,
            'results': results
        }
        save_report(report_data)
        session['last_report'] = report_data
    
    return render_template('diagnosis.html', results=results, symptoms=selected_symptoms)

@app.route('/diagnose_by_disease', methods=['GET', 'POST'])
def diagnose_by_disease_route():
    if request.method == 'GET':
        disease_name = request.args.get('disease')
        if disease_name and disease_name in diseases:
            return render_template('disease_validation.html', 
                                disease=disease_name, 
                                symptoms=diseases[disease_name]['symptoms'],
                                diseases=sorted(diseases.keys()))
        return render_template('disease_validation.html', diseases=sorted(diseases.keys()))
    
    disease_name = request.form.get('disease')
    
    if not disease_name:
        return render_template('disease_validation.html', 
                            error="Please select a disease",
                            diseases=sorted(diseases.keys()))
    
    if disease_name not in diseases:
        return render_template('disease_validation.html', 
                            error="Invalid disease selected",
                            diseases=sorted(diseases.keys()))
    
    user_responses = {}
    disease_symptoms = diseases[disease_name]['symptoms']
    
    for symptom in disease_symptoms:
        symptom_id = f"symptom_{symptom.replace(' ', '_').lower()}"
        has_symptom = request.form.get(symptom_id) == 'yes'
        user_responses[symptom] = has_symptom
    
    result = diagnose_by_disease(diseases, disease_name, user_responses)
    
    if result:
        # Save the diagnosis report
        report_data = {
            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'method': 'Disease-based',
            'input': disease_name,
            'user_responses': user_responses,
            'result': result
        }
        save_report(report_data)
        session['last_report'] = report_data
    
    return render_template('disease_validation.html', 
                         disease=disease_name,
                         symptoms=disease_symptoms,
                         result=result,
                         responses=user_responses,
                         diseases=sorted(diseases.keys()))

@app.route('/get_symptoms', methods=['POST'])
def get_symptoms():
    disease = request.form.get('disease')
    if disease in diseases:
        return jsonify({
            'symptoms': diseases[disease]['symptoms'],
            'treatment': diseases[disease].get('treatment', ''),
            'medicines': diseases[disease].get('medicines', '')
        })
    return jsonify({'symptoms': []})

@app.route('/history')
def history():
    reports = get_reports()
    return render_template('history.html', reports=reports)

if __name__ == '__main__':
    app.run(debug=True)