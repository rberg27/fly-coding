// Plan Review Screen JavaScript

const API_URL = 'http://localhost:8000';

// Hardcoded issues for review
let issues = [
    {
        id: 'issue-001',
        title: 'Project Setup',
        description: 'Initialize repository, setup development environment, and configure basic project structure.'
    },
    {
        id: 'issue-002',
        title: 'Build Core Features',
        description: 'Implement the main functionality based on requirements including user interface and backend logic.'
    }
];

// Navigate back
document.getElementById('backBtn').addEventListener('click', () => {
    window.location.href = 'planning.html';
});

// Continue to policy
document.getElementById('continuePolicyBtn').addEventListener('click', () => {
    // Store issues for later use
    sessionStorage.setItem('planIssues', JSON.stringify(issues));
    window.location.href = 'policy.html';
});

// Render issues
function renderIssues() {
    const issuesListDiv = document.getElementById('issuesList');

    if (issues.length === 0) {
        issuesListDiv.innerHTML = `
            <div class="empty-state">
                <h3>No issues in the plan</h3>
                <p>All tasks have been removed</p>
            </div>
        `;
        return;
    }

    issuesListDiv.innerHTML = issues.map((issue, index) => `
        <div class="issue-card" data-index="${index}">
            <div class="issue-content">
                <div class="issue-header">
                    <span class="issue-id">${issue.id}</span>
                    <span class="issue-title">${issue.title}</span>
                </div>
                <div class="issue-description">${issue.description}</div>
            </div>
            <div class="issue-actions">
                <button class="btn-delete" onclick="deleteIssue(${index})">
                    Delete
                </button>
            </div>
        </div>
    `).join('');
}

// Delete issue
function deleteIssue(index) {
    if (confirm('Are you sure you want to delete this issue?')) {
        issues.splice(index, 1);
        renderIssues();
    }
}

// Initial render
renderIssues();
