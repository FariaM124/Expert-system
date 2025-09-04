// Main functionality
document.addEventListener('DOMContentLoaded', function() {
    // Common elements
    const symptomSearch = document.getElementById('symptom-search');
    const symptomList = document.getElementById('symptom-list');
    const selectedSymptoms = new Set();
    const selectedSymptomsContainer = document.getElementById('selected-symptoms');
    const clearSymptomsBtn = document.getElementById('clear-symptoms');
    const diseaseSelect = document.getElementById('disease-select');

    // Clear all symptoms
    if (clearSymptomsBtn) {
        clearSymptomsBtn.addEventListener('click', function() {
            // Clear all checkboxes
            const checkboxes = document.querySelectorAll('input[name="symptoms"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = false;
            });
            
            // Clear selected symptoms
            selectedSymptoms.clear();
            updateSelectedSymptoms();
            
            // Clear search
            if (symptomSearch) {
                symptomSearch.value = '';
                // Show all symptoms
                const symptoms = Array.from(symptomList.getElementsByClassName('symptom-item'));
                symptoms.forEach(symptom => {
                    symptom.style.display = 'block';
                });
            }
        });
    }

    // Symptom search functionality
    if (symptomSearch) {
        symptomSearch.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const symptoms = Array.from(symptomList.getElementsByClassName('symptom-item'));
            
            symptoms.forEach(symptom => {
                const text = symptom.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    symptom.style.display = 'block';
                } else {
                    symptom.style.display = 'none';
                }
            });
        });
    }

    // Handle symptom selection
    if (symptomList) {
        symptomList.addEventListener('change', function(e) {
            if (e.target.type === 'checkbox') {
                const symptomText = e.target.value;
                
                if (e.target.checked) {
                    selectedSymptoms.add(symptomText);
                } else {
                    selectedSymptoms.delete(symptomText);
                }
                
                updateSelectedSymptoms();
            }
        });
    }

    function updateSelectedSymptoms() {
        if (selectedSymptomsContainer) {
            selectedSymptomsContainer.innerHTML = '';
            if (selectedSymptoms.size === 0) {
                selectedSymptomsContainer.innerHTML = '<div class="text-muted">No symptoms selected</div>';
                return;
            }
            selectedSymptoms.forEach(symptom => {
                const pill = document.createElement('span');
                pill.className = 'badge bg-primary me-2 mb-2';
                pill.textContent = symptom;
                
                const removeBtn = document.createElement('button');
                removeBtn.className = 'btn-close btn-close-white ms-2';
                removeBtn.setAttribute('aria-label', 'Remove');
                removeBtn.onclick = (e) => {
                    e.preventDefault();
                    const checkbox = document.querySelector(`input[name="symptoms"][value="${symptom}"]`);
                    if (checkbox) checkbox.checked = false;
                    selectedSymptoms.delete(symptom);
                    updateSelectedSymptoms();
                };
                
                pill.appendChild(removeBtn);
                selectedSymptomsContainer.appendChild(pill);
            });
        }
    }

    // Disease-based diagnosis form
    if (diseaseSelect) {
        diseaseSelect.addEventListener('change', function() {
            if (!this.value) return;
            
            // If we're on the disease validation page, submit the form to load symptoms
            if (window.location.pathname.includes('diagnose_by_disease')) {
                window.location.href = `/diagnose_by_disease?disease=${encodeURIComponent(this.value)}`;
                return;
            }

            // Otherwise, load symptoms dynamically
            const symptomForm = document.getElementById('symptom-form');
            fetch('/get_symptoms', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: `disease=${encodeURIComponent(this.value)}`
            })
            .then(response => response.json())
            .then(data => {
                if (symptomForm && data.symptoms) {
                    symptomForm.innerHTML = '<div class="symptoms-checklist mb-3">';
                    data.symptoms.forEach(symptom => {
                        const safeSymptomId = symptom.replace(/\s+/g, '_').toLowerCase();
                        const div = document.createElement('div');
                        div.className = 'symptom-check-item mb-2 p-3 border rounded';
                        div.innerHTML = `
                            <div class="form-check">
                                <input class="form-check-input" type="radio" 
                                       name="symptom_${safeSymptomId}" 
                                       value="yes" 
                                       id="${safeSymptomId}_yes" 
                                       required>
                                <label class="form-check-label" for="${safeSymptomId}_yes">
                                    <i class="fas fa-check text-success me-2"></i>${symptom}
                                </label>
                            </div>
                            <div class="form-check">
                                <input class="form-check-input" type="radio" 
                                       name="symptom_${safeSymptomId}" 
                                       value="no" 
                                       id="${safeSymptomId}_no" 
                                       checked>
                                <label class="form-check-label" for="${safeSymptomId}_no">
                                    <i class="fas fa-times text-danger me-2"></i>I don't have this symptom
                                </label>
                            </div>
                        `;
                        symptomForm.appendChild(div);
                    });
                }
            })
            .catch(error => {
                console.error('Error fetching symptoms:', error);
                if (symptomForm) {
                    symptomForm.innerHTML = '<div class="alert alert-danger">Error loading symptoms. Please try again.</div>';
                }
            });
        });
    }

    // Initialize confidence bars
    const confidenceBars = document.querySelectorAll('.confidence-bar');
    confidenceBars.forEach(bar => {
        const confidence = parseFloat(bar.getAttribute('data-confidence'));
        
        // Animate the width
        setTimeout(() => {
            bar.style.width = `${confidence}%`;
        }, 100);
        
        // Set the color based on confidence level
        if (confidence < 30) {
            bar.classList.add('bg-danger');
        } else if (confidence < 70) {
            bar.classList.add('bg-warning');
        } else {
            bar.classList.add('bg-success');
        }
    });

    // Add hover effect to result cards
    const resultCards = document.querySelectorAll('.result-card');
    resultCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.boxShadow = '0 5px 15px rgba(0,0,0,0.1)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
        });
    });

    // Handle form submissions
    const symptomsForm = document.querySelector('form[action*="diagnose_by_symptoms"]');
    if (symptomsForm) {
        symptomsForm.addEventListener('submit', function(e) {
            const checkedSymptoms = document.querySelectorAll('input[name="symptoms"]:checked');
            if (checkedSymptoms.length === 0) {
                e.preventDefault();
                alert('Please select at least one symptom');
            }
        });
    }
}); 