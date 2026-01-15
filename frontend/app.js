// Fly Coding Frontend

const API_URL = 'http://localhost:8000';

// Check backend connection on load
async function checkBackend() {
    const statusDiv = document.getElementById('status');

    try {
        const response = await fetch(`${API_URL}/`);
        const data = await response.json();

        if (data.message === "Hello Fly Coding") {
            statusDiv.innerHTML = `
                <p class="success">✓ Connected to backend</p>
                <p>${data.message}</p>
            `;
        } else {
            statusDiv.innerHTML = '<p class="error">✗ Unexpected response from backend</p>';
        }
    } catch (error) {
        statusDiv.innerHTML = `
            <p class="error">✗ Cannot connect to backend</p>
            <p class="hint">Make sure the server is running: <code>uvicorn main:app --reload</code></p>
        `;
    }
}

// Event listeners
document.getElementById('startBtn').addEventListener('click', () => {
    window.location.href = 'planning.html';
});

// Initialize
checkBackend();
