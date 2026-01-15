// Policy Screen JavaScript

const API_URL = 'http://localhost:8000';

// Load saved email if available
const savedEmail = localStorage.getItem('userEmail') || '';
document.getElementById('emailInput').value = savedEmail;

// Navigate back
document.getElementById('backBtn').addEventListener('click', () => {
    window.location.href = 'review.html';
});

// Create project and start agent
document.getElementById('createProjectBtn').addEventListener('click', async () => {
    const email = document.getElementById('emailInput').value.trim();

    // Validate email
    if (!email) {
        alert('Please enter your email address');
        document.getElementById('emailInput').focus();
        return;
    }

    if (!isValidEmail(email)) {
        alert('Please enter a valid email address');
        document.getElementById('emailInput').focus();
        return;
    }

    // Save email
    localStorage.setItem('userEmail', email);

    // Get project data from session storage
    const projectData = JSON.parse(sessionStorage.getItem('currentProject') || '{}');
    const planIssues = JSON.parse(sessionStorage.getItem('planIssues') || '[]');

    // Create project object
    const project = {
        ...projectData,
        email: email,
        issues: planIssues,
        status: 'created',
        createdAt: new Date().toISOString()
    };

    // Store complete project
    sessionStorage.setItem('currentProject', JSON.stringify(project));

    // Disable button and show loading
    const btn = document.getElementById('createProjectBtn');
    btn.disabled = true;
    btn.textContent = 'Creating Project...';

    try {
        // TODO: Call API to create project
        // For now, simulate delay and navigate to desktop review
        await new Promise(resolve => setTimeout(resolve, 1500));

        // Navigate to desktop review (monitoring screen)
        window.location.href = 'desktop.html';
    } catch (error) {
        alert(`Error creating project: ${error.message}`);
        btn.disabled = false;
        btn.textContent = 'Create Project & Start Agent 🚀';
    }
});

// Validate email format
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Auto-focus email input if empty
if (!savedEmail) {
    document.getElementById('emailInput').focus();
}
