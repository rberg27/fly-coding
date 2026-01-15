// Dashboard Screen JavaScript

const API_URL = 'http://localhost:8000';

let currentProject = null;
let pollingInterval = null;
let currentQuestion = null;

// Initialize dashboard
async function initDashboard() {
    // Load project from session storage
    const projectData = sessionStorage.getItem('currentProject');
    if (projectData) {
        currentProject = JSON.parse(projectData);
        document.getElementById('projectName').textContent = currentProject.name || 'My Project';
    }

    // Set initial status
    updateStatus('running', 'Agent is working...');

    // Load initial data
    await Promise.all([
        updateProgress(),
        checkForQuestions()
    ]);

    // Start polling
    startPolling();
}

// Update status indicator
function updateStatus(status, text) {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');

    statusDot.className = `status-dot ${status}`;
    statusText.textContent = text;
}

// Update progress from BEADS
async function updateProgress() {
    try {
        const response = await fetch(`${API_URL}/api/beads/stats`);
        const data = await response.json();

        const completed = data.by_status?.closed || 0;
        const total = data.total || 0;

        document.getElementById('completedIssues').textContent = completed;
        document.getElementById('totalIssues').textContent = total;

        const progress = total > 0 ? (completed / total) * 100 : 0;
        document.getElementById('progressFill').style.width = `${progress}%`;

    } catch (error) {
        console.error('Error updating progress:', error);
    }
}

// Check for pending questions
async function checkForQuestions() {
    try {
        const response = await fetch(`${API_URL}/api/email/pending`);
        const data = await response.json();

        if (data.count > 0) {
            // Get the first pending question
            const questions = Object.values(data.questions);
            if (questions.length > 0) {
                currentQuestion = questions[0];
                displayQuestion(currentQuestion);
            }
        } else {
            hideQuestion();
        }
    } catch (error) {
        console.error('Error checking for questions:', error);
    }
}

// Display question to user
function displayQuestion(question) {
    document.getElementById('questionCard').style.display = 'block';
    document.getElementById('noQuestionCard').style.display = 'none';

    // Update status
    updateStatus('paused', 'Waiting for your input');

    // Display question text
    document.getElementById('questionText').textContent = question.question;

    // Display options
    const optionsDiv = document.getElementById('questionOptions');
    optionsDiv.innerHTML = '';

    (question.options || []).forEach((option, index) => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = option;
        btn.onclick = () => handleResponse(option);
        optionsDiv.appendChild(btn);
    });

    // Display context if available
    if (question.context) {
        const contextDiv = document.getElementById('questionContext');
        contextDiv.style.display = 'block';
        contextDiv.querySelector('small').textContent = question.context;
    }

    // Add to activity log
    addActivity('Question received', 'Agent needs your input');
}

// Hide question section
function hideQuestion() {
    document.getElementById('questionCard').style.display = 'none';
    document.getElementById('noQuestionCard').style.display = 'block';
    currentQuestion = null;
}

// Handle user response
async function handleResponse(response) {
    if (!currentQuestion) return;

    try {
        // Highlight selected option
        const buttons = document.querySelectorAll('.option-btn');
        buttons.forEach(btn => {
            if (btn.textContent === response) {
                btn.classList.add('selected');
                btn.disabled = true;
            } else {
                btn.disabled = true;
            }
        });

        // TODO: Send response to backend
        // For now, simulate by hiding the question after a delay
        addActivity('Response sent', `You selected: ${response}`);

        setTimeout(() => {
            hideQuestion();
            updateStatus('running', 'Agent is working...');
        }, 1000);

    } catch (error) {
        console.error('Error sending response:', error);
        alert('Failed to send response. Please try again.');
    }
}

// Add activity to log
function addActivity(title, text) {
    const activityLog = document.getElementById('activityLog');

    const item = document.createElement('div');
    item.className = 'activity-item';

    const time = document.createElement('span');
    time.className = 'activity-time';
    time.textContent = new Date().toLocaleTimeString();

    const activityText = document.createElement('span');
    activityText.className = 'activity-text';
    activityText.textContent = text;

    item.appendChild(time);
    item.appendChild(activityText);

    // Add to top of log
    activityLog.insertBefore(item, activityLog.firstChild);

    // Keep only last 10 items
    while (activityLog.children.length > 10) {
        activityLog.removeChild(activityLog.lastChild);
    }
}

// Start polling for updates
function startPolling() {
    // Poll every 5 seconds
    pollingInterval = setInterval(async () => {
        await Promise.all([
            updateProgress(),
            checkForQuestions()
        ]);
    }, 5000);
}

// Stop polling
function stopPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

// Refresh preview
document.getElementById('refreshPreviewBtn').addEventListener('click', () => {
    const frame = document.getElementById('previewFrame');
    if (frame.src) {
        frame.src = frame.src; // Reload iframe
    }
    addActivity('Preview refreshed', 'Reloaded live preview');
});

// View Desktop button
document.getElementById('viewDesktopBtn').addEventListener('click', () => {
    // TODO: Open desktop review screen
    alert('Desktop review coming soon!');
});

// Handle page visibility change (pause polling when tab is hidden)
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        stopPolling();
    } else {
        startPolling();
        // Immediately check for updates when tab becomes visible
        updateProgress();
        checkForQuestions();
    }
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    stopPolling();
});

// Initialize on load
initDashboard();
