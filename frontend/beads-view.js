// BEADS View Screen JavaScript

const API_URL = 'http://localhost:8000';

let allIssues = [];

// Navigate back to dashboard
document.getElementById('backBtn').addEventListener('click', () => {
    window.location.href = 'desktop.html';
});

// Load issues
async function loadIssues() {
    try {
        showLoading();

        // Fetch all issues
        const response = await fetch(`${API_URL}/api/beads/issues?limit=1000`);
        if (!response.ok) {
            throw new Error('Failed to fetch issues');
        }

        allIssues = await response.json();

        if (allIssues.length === 0) {
            showEmpty();
            return;
        }

        // Group issues by status
        const grouped = groupByStatus(allIssues);

        // Update stats
        updateStats(grouped);

        // Display issues
        displayIssues(grouped);

        hideLoading();

    } catch (error) {
        console.error('Error loading issues:', error);
        hideLoading();
        showEmpty();
    }
}

// Group issues by status
function groupByStatus(issues) {
    const grouped = {
        open: [],
        in_progress: [],
        completed: []
    };

    issues.forEach(issue => {
        const status = issue.status?.toLowerCase() || 'open';

        if (status === 'closed' || status === 'done') {
            grouped.completed.push(issue);
        } else if (status === 'in_progress' || status === 'in progress') {
            grouped.in_progress.push(issue);
        } else {
            grouped.open.push(issue);
        }
    });

    return grouped;
}

// Update statistics
function updateStats(grouped) {
    const total = allIssues.length;
    const completed = grouped.completed.length;
    const inProgress = grouped.in_progress.length;
    const open = grouped.open.length;

    // Update counts
    document.getElementById('totalIssues').textContent = total;
    document.getElementById('completedIssues').textContent = completed;
    document.getElementById('inProgressIssues').textContent = inProgress;
    document.getElementById('openIssues').textContent = open;

    // Update column counts
    document.getElementById('openCount').textContent = open;
    document.getElementById('progressCount').textContent = inProgress;
    document.getElementById('completedCount').textContent = completed;

    // Update progress bar segments
    if (total > 0) {
        const completedPercent = (completed / total) * 100;
        const inProgressPercent = (inProgress / total) * 100;
        const openPercent = (open / total) * 100;

        document.getElementById('completedSegment').style.width = `${completedPercent}%`;
        document.getElementById('inProgressSegment').style.width = `${inProgressPercent}%`;
        document.getElementById('openSegment').style.width = `${openPercent}%`;
    }
}

// Display issues in their respective columns
function displayIssues(grouped) {
    displayIssueList('openIssues', grouped.open);
    displayIssueList('inProgressIssues', grouped.in_progress);
    displayIssueList('completedIssues', grouped.completed);
}

// Display a list of issues
function displayIssueList(containerId, issues) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';

    if (issues.length === 0) {
        container.innerHTML = '<p class="empty-message">No issues</p>';
        return;
    }

    issues.forEach(issue => {
        const card = createIssueCard(issue);
        container.appendChild(card);
    });
}

// Create an issue card element
function createIssueCard(issue) {
    const card = document.createElement('div');
    card.className = `issue-card priority-${issue.priority || 3}`;

    const id = document.createElement('div');
    id.className = 'issue-id';
    id.textContent = issue.id || 'N/A';

    const title = document.createElement('div');
    title.className = 'issue-title';
    title.textContent = issue.title || 'Untitled';

    const meta = document.createElement('div');
    meta.className = 'issue-meta';

    const type = document.createElement('span');
    type.className = 'issue-type';
    type.textContent = issue.type || 'task';

    const priority = document.createElement('span');
    priority.className = 'issue-priority';
    priority.textContent = `P${issue.priority || 3}`;

    meta.appendChild(type);
    meta.appendChild(priority);

    card.appendChild(id);
    card.appendChild(title);
    card.appendChild(meta);

    // Add click handler
    card.addEventListener('click', () => {
        showIssueDetails(issue);
    });

    return card;
}

// Show issue details (placeholder)
function showIssueDetails(issue) {
    alert(`Issue: ${issue.id}\n\nTitle: ${issue.title}\n\nType: ${issue.type}\nPriority: ${issue.priority}\nStatus: ${issue.status}`);
}

// Show loading state
function showLoading() {
    document.getElementById('loadingState').style.display = 'block';
    document.querySelector('.progress-section').style.display = 'none';
    document.querySelector('.issues-section').style.display = 'none';
}

// Hide loading state
function hideLoading() {
    document.getElementById('loadingState').style.display = 'none';
    document.querySelector('.progress-section').style.display = 'block';
    document.querySelector('.issues-section').style.display = 'grid';
}

// Show empty state
function showEmpty() {
    document.getElementById('emptyState').style.display = 'block';
    document.querySelector('.progress-section').style.display = 'none';
    document.querySelector('.issues-section').style.display = 'none';
}

// Initialize on load
loadIssues();
