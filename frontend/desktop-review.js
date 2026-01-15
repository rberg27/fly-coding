// Desktop Review Screen JavaScript

const API_URL = 'http://localhost:8000';

let currentProject = null;
let diffData = null;

// Navigate back to dashboard
document.getElementById('backBtn').addEventListener('click', () => {
    window.location.href = 'desktop.html';
});

// Navigate back from success state
document.getElementById('backToDashboardBtn')?.addEventListener('click', () => {
    window.location.href = 'desktop.html';
});

// Initialize review screen
async function initReview() {
    // Load project from session storage
    const projectData = sessionStorage.getItem('currentProject');
    if (projectData) {
        currentProject = JSON.parse(projectData);
        document.getElementById('projectName').textContent = currentProject.name || 'My Project';
    }

    // Load diff data
    await loadDiff();
}

// Load git diff
async function loadDiff() {
    try {
        showLoading();

        // Get project path
        const projectPath = currentProject?.path || '/tmp/test-project';

        // Fetch diff from API
        const response = await fetch(
            `${API_URL}/api/git/diff?repo_path=${encodeURIComponent(projectPath)}&base_branch=main&target_branch=agent-work`
        );

        if (!response.ok) {
            throw new Error('Failed to fetch diff');
        }

        const data = await response.json();
        diffData = data.diff;

        if (!diffData || diffData.total_changes === 0) {
            showEmpty();
            return;
        }

        // Display diff summary
        displayDiffSummary(diffData);
        hideLoading();

    } catch (error) {
        console.error('Error loading diff:', error);
        hideLoading();
        // Show mock data for demo
        showMockData();
    }
}

// Display diff summary
function displayDiffSummary(diff) {
    // Update stats
    document.getElementById('filesChanged').textContent = diff.files_changed?.length || 0;
    document.getElementById('insertions').textContent = diff.insertions || 0;
    document.getElementById('deletions').textContent = diff.deletions || 0;

    // Display files list
    displayFilesList(diff.files_changed || []);
}

// Display files changed
function displayFilesList(files) {
    const filesList = document.getElementById('filesList');
    filesList.innerHTML = '';

    if (files.length === 0) {
        filesList.innerHTML = '<p class="empty-message">No files changed</p>';
        return;
    }

    files.forEach(file => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.textContent = file;
        filesList.appendChild(fileItem);
    });
}

// Show mock data for demo
function showMockData() {
    const mockDiff = {
        files_changed: [
            'backend/main.py',
            'frontend/index.html',
            'frontend/style.css',
            'README.md'
        ],
        insertions: 156,
        deletions: 42,
        total_changes: 198
    };

    displayDiffSummary(mockDiff);
    hideLoading();
}

// View full diff
document.getElementById('viewDiffBtn').addEventListener('click', async () => {
    try {
        // In a real implementation, this would open a new window/tab with the full diff
        // For now, show an alert
        alert('Full diff view would open here.\n\nIn production, this would show:\n- Color-coded line-by-line diff\n- Side-by-side comparison\n- File tree navigation\n\nFor now, use "git diff main...agent-work" in your terminal.');

    } catch (error) {
        console.error('Error viewing diff:', error);
        alert('Failed to view diff. Please try again.');
    }
});

// Merge to main
document.getElementById('mergeBtn').addEventListener('click', async () => {
    const confirmMerge = confirm(
        'Are you sure you want to merge to main?\n\n' +
        `This will merge ${diffData?.files_changed?.length || 0} file(s) with ` +
        `${diffData?.insertions || 0} insertions and ${diffData?.deletions || 0} deletions.`
    );

    if (!confirmMerge) {
        return;
    }

    try {
        // Disable button
        const mergeBtn = document.getElementById('mergeBtn');
        mergeBtn.disabled = true;
        mergeBtn.textContent = 'Merging...';

        // Get project path
        const projectPath = currentProject?.path || '/tmp/test-project';

        // Call merge API
        const response = await fetch(`${API_URL}/api/git/merge`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                repo_path: projectPath,
                branch_name: 'agent-work',
                into_branch: 'main',
                no_ff: true
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Merge failed');
        }

        const result = await response.json();

        // Show success
        showSuccess();

    } catch (error) {
        console.error('Error merging:', error);
        alert(`Merge failed: ${error.message}`);

        // Re-enable button
        const mergeBtn = document.getElementById('mergeBtn');
        mergeBtn.disabled = false;
        mergeBtn.innerHTML = '<span class="btn-icon">🔀</span>Merge to Main';
    }
});

// Show loading state
function showLoading() {
    document.getElementById('loadingState').style.display = 'block';
    document.querySelector('.project-info').style.display = 'none';
    document.querySelector('.diff-summary').style.display = 'none';
    document.querySelector('.actions-section').style.display = 'none';
}

// Hide loading state
function hideLoading() {
    document.getElementById('loadingState').style.display = 'none';
    document.querySelector('.project-info').style.display = 'block';
    document.querySelector('.diff-summary').style.display = 'block';
    document.querySelector('.actions-section').style.display = 'block';
}

// Show empty state
function showEmpty() {
    document.getElementById('emptyState').style.display = 'block';
    document.querySelector('.project-info').style.display = 'none';
    document.querySelector('.diff-summary').style.display = 'none';
    document.querySelector('.actions-section').style.display = 'none';
}

// Show success state
function showSuccess() {
    document.getElementById('successState').style.display = 'flex';
}

// Initialize on load
initReview();
