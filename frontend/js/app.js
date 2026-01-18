// ================================
// Configuration
// ================================
const API_URL = 'http://localhost:5000';

// ================================
// DOM Elements
// ================================
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadProgress = document.getElementById('uploadProgress');
const progressCircle = document.getElementById('progressCircle');
const progressPercent = document.getElementById('progressPercent');
const progressText = document.getElementById('progressText');
const resultsSection = document.getElementById('results');
const closeResults = document.getElementById('closeResults');
const themeToggle = document.getElementById('themeToggle');
const toast = document.getElementById('toast');
const toastMessage = document.getElementById('toastMessage');
const refreshHistory = document.getElementById('refreshHistory');
const historyGrid = document.getElementById('historyGrid');
const totalProcessed = document.getElementById('totalProcessed');
const userInfo = document.getElementById('userInfo');
const userName = document.getElementById('userName');
const btnLogout = document.getElementById('btnLogout');

// ================================
// Theme Toggle
// ================================
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function updateThemeIcon(theme) {
    const icon = themeToggle.querySelector('i');
    icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
}

themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
    showToast(`Switched to ${newTheme} mode`);
});

// ================================
// Toast Notification
// ================================
function showToast(message, duration = 3000) {
    toastMessage.textContent = message;
    toast.classList.remove('hidden');
    setTimeout(() => {
        toast.classList.add('hidden');
    }, duration);
}

// ================================
// File Upload Handling
// ================================
uploadArea.addEventListener('click', () => {
    fileInput.click();
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileUpload(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileUpload(e.target.files[0]);
    }
});

// ================================
// File Upload and Processing
// ================================
async function handleFileUpload(file) {
    // Validate file
    const maxSize = 16 * 1024 * 1024; // 16MB
    const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg', 'image/tiff', 'image/bmp'];

    if (file.size > maxSize) {
        showToast('File size exceeds 16MB limit');
        return;
    }

    if (!allowedTypes.includes(file.type)) {
        showToast('Invalid file type. Please upload PDF or image files.');
        return;
    }

    // Show progress
    document.querySelector('.upload-content').classList.add('hidden');
    uploadProgress.classList.remove('hidden');

    // Create form data
    const formData = new FormData();
    formData.append('file', file);

    try {
        // Simulate progress animation
        animateProgress(0, 30, 500);

        // Make API request
        const response = await fetch(`${API_URL}/api/process`, {
            method: 'POST',
            body: formData
        });

        animateProgress(30, 70, 500);

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        animateProgress(70, 100, 500);

        if (data.success) {
            setTimeout(() => {
                displayResults(data);
                resetUploadArea();
                loadHistory();
                showToast('Document processed successfully!');
            }, 1000);
        } else {
            throw new Error(data.error || 'Processing failed');
        }

    } catch (error) {
        console.error('Upload error:', error);
        showToast(`Error: ${error.message}`);
        resetUploadArea();
    }
}

function animateProgress(from, to, duration) {
    const start = Date.now();
    const circumference = 2 * Math.PI * 54;

    const animate = () => {
        const elapsed = Date.now() - start;
        const progress = Math.min(elapsed / duration, 1);
        const current = from + (to - from) * progress;

        progressPercent.textContent = `${Math.round(current)}%`;
        const offset = circumference - (current / 100) * circumference;
        progressCircle.style.strokeDashoffset = offset;

        if (progress < 1) {
            requestAnimationFrame(animate);
        }
    };

    animate();
}

function resetUploadArea() {
    setTimeout(() => {
        document.querySelector('.upload-content').classList.remove('hidden');
        uploadProgress.classList.add('hidden');
        progressPercent.textContent = '0%';
        progressCircle.style.strokeDashoffset = 339.292;
        fileInput.value = '';
    }, 1000);
}

// ================================
// Display Results
// ================================
function displayResults(data) {
    // Scroll to results
    resultsSection.classList.remove('hidden');
    resultsSection.scrollIntoView({ behavior: 'smooth' });

    // Document Classification
    const classification = data.processing_stages.classification;
    document.getElementById('docType').textContent = formatDocumentType(classification.document_type);

    const confidence = classification.confidence;
    document.getElementById('confidenceText').textContent = `${confidence}%`;
    document.getElementById('confidenceFill').style.width = `${confidence}%`;

    // Extracted Data
    const extractedData = data.extracted_data;
    const extractedDataContainer = document.getElementById('extractedData');
    extractedDataContainer.innerHTML = '';

    for (const [key, value] of Object.entries(extractedData)) {
        if (value && key !== 'document_type') {
            const dataItem = document.createElement('div');
            dataItem.className = 'data-item';

            let displayValue = value;
            if (Array.isArray(value)) {
                displayValue = value.length > 0 ? value.join(', ') : 'N/A';
            }

            dataItem.innerHTML = `
                <strong>${formatKey(key)}</strong>
                <span>${displayValue || 'N/A'}</span>
            `;
            extractedDataContainer.appendChild(dataItem);
        }
    }

    // Validation Results
    const validation = data.processing_stages.validation;
    document.getElementById('validationScore').textContent = validation.validation_score;
    document.getElementById('completeness').textContent = `${validation.completeness}%`;

    const circumference = 2 * Math.PI * 45;
    const offset = circumference - (validation.validation_score / 100) * circumference;
    document.getElementById('validationCircle').style.strokeDashoffset = offset;

    // Validation Errors
    const errorsContainer = document.getElementById('validationErrors');
    errorsContainer.innerHTML = '';
    if (validation.errors.length > 0) {
        validation.errors.forEach(error => {
            const item = document.createElement('div');
            item.className = 'validation-item error';
            item.innerHTML = `<i class="fas fa-exclamation-circle"></i><span>${error}</span>`;
            errorsContainer.appendChild(item);
        });
    }

    // Validation Warnings
    const warningsContainer = document.getElementById('validationWarnings');
    warningsContainer.innerHTML = '';
    if (validation.warnings.length > 0) {
        validation.warnings.forEach(warning => {
            const item = document.createElement('div');
            item.className = 'validation-item warning';
            item.innerHTML = `<i class="fas fa-exclamation-triangle"></i><span>${warning}</span>`;
            warningsContainer.appendChild(item);
        });
    }

    // Processing Stages
    const stagesContainer = document.getElementById('stagesInfo');
    stagesContainer.innerHTML = '';

    const stages = [
        { name: 'OCR', data: data.processing_stages.ocr },
        { name: 'Classification', data: classification },
        { name: 'NLP', data: data.processing_stages.nlp }
    ];

    stages.forEach(stage => {
        const stageItem = document.createElement('div');
        stageItem.className = 'stage-item';

        let stageInfo = '';
        if (stage.name === 'OCR') {
            stageInfo = `Confidence: ${stage.data.confidence}%, Words: ${stage.data.word_count}`;
        } else if (stage.name === 'Classification') {
            stageInfo = `Type: ${formatDocumentType(stage.data.document_type)}, Confidence: ${stage.data.confidence}%`;
        } else if (stage.name === 'NLP') {
            stageInfo = `Entities: ${stage.data.entities_found}, Amounts: ${stage.data.amounts_found}, Dates: ${stage.data.dates_found}`;
        }

        stageItem.innerHTML = `
            <i class="fas fa-check-circle success"></i>
            <div>
                <strong>${stage.name}</strong>
                <p style="font-size: 0.875rem; color: var(--text-secondary); margin: 0;">${stageInfo}</p>
            </div>
        `;
        stagesContainer.appendChild(stageItem);
    });
}

// ================================
// History Functions
// ================================
async function loadHistory() {
    try {
        const response = await fetch(`${API_URL}/api/history`);
        const data = await response.json();

        if (data.success && data.files.length > 0) {
            totalProcessed.textContent = data.count;
            displayHistory(data.files);
        } else {
            historyGrid.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-history"></i>
                    <p>No documents processed yet</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading history:', error);
        showToast('Failed to load history');
    }
}

function displayHistory(files) {
    historyGrid.innerHTML = '';

    files.forEach(file => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';

        const date = new Date(file.timestamp).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });

        historyItem.innerHTML = `
            <h4 style="margin-bottom: 0.5rem; color: var(--primary);">${file.filename}</h4>
            <p style="font-size: 0.875rem; color: var(--text-secondary); margin-bottom: 0.5rem;">${date}</p>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span class="value">${formatDocumentType(file.document_type)}</span>
                <div class="confidence-bar" style="width: 100px; height: 8px;">
                    <div class="confidence-fill" style="width: ${file.validation_score}%; height: 100%;"></div>
                </div>
            </div>
        `;

        historyGrid.appendChild(historyItem);
    });
}

refreshHistory.addEventListener('click', () => {
    loadHistory();
    showToast('History refreshed');
});

// ================================
// Utility Functions
// ================================
function formatKey(key) {
    return key
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase());
}

function formatDocumentType(type) {
    const types = {
        'invoice': 'Invoice',
        'bank_statement': 'Bank Statement',
        'loan_form': 'Loan Form',
        'kyc_document': 'KYC Document',
        'cheque': 'Cheque',
        'pay_slip': 'Pay Slip',
        'unknown': 'Unknown'
    };
    return types[type] || type;
}

// ================================
// Close Results
// ================================
closeResults.addEventListener('click', () => {
    resultsSection.classList.add('hidden');
});

// ================================
// Navigation
// ================================
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();

        // Update active state
        document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
        link.classList.add('active');

        // Scroll to section
        const target = link.getAttribute('href');
        document.querySelector(target).scrollIntoView({ behavior: 'smooth' });
    });
});

// ================================
// Authentication Check
// ================================
function checkAuthentication() {
    const user = localStorage.getItem('user');

    if (!user) {
        // Not logged in, redirect to login
        window.location.href = 'login.html';
        return false;
    }

    try {
        const userData = JSON.parse(user);

        if (!userData.loggedIn) {
            window.location.href = 'login.html';
            return false;
        }

        // Display user info
        if (userInfo && userName) {
            const displayName = userData.firstName || userData.email.split('@')[0];
            userName.textContent = displayName;
            userInfo.classList.remove('hidden');
        }

        if (btnLogout) {
            btnLogout.classList.remove('hidden');
        }

        return true;
    } catch (e) {
        console.error('Error parsing user data:', e);
        window.location.href = 'login.html';
        return false;
    }
}

// ================================
// Logout Handler
// ================================
if (btnLogout) {
    btnLogout.addEventListener('click', () => {
        if (confirm('Are you sure you want to logout?')) {
            localStorage.removeItem('user');
            localStorage.removeItem('rememberMe');
            showToast('Logged out successfully');
            setTimeout(() => {
                window.location.href = 'login.html';
            }, 1000);
        }
    });
}

// ================================
// Initialize
// ================================
document.addEventListener('DOMContentLoaded', () => {
    // Check authentication first
    if (!checkAuthentication()) {
        return; // Stop initialization if not authenticated
    }

    initTheme();
    loadHistory();

    // Check API status
    fetch(`${API_URL}/api/status`)
        .then(response => response.json())
        .then(data => {
            if (data.status === 'healthy') {
                showToast('Connected to API successfully!');
            }
        })
        .catch(error => {
            console.error('API connection error:', error);
            showToast('Warning: Cannot connect to backend API. Make sure it\'s running on port 5000.');
        });
});
