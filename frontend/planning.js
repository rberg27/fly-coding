// Planning Screen with Terminal JavaScript

const API_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000';

let sessionId = null;
let ws = null;
let messageCount = 0;

// Navigate back to hub
document.getElementById('backBtn').addEventListener('click', () => {
    if (ws) {
        ws.close();
    }
    window.location.href = 'index.html';
});

// Start conversation
document.getElementById('startConversationBtn').addEventListener('click', () => {
    const projectName = document.getElementById('projectName').value.trim();

    if (!projectName) {
        alert('Please enter a project name');
        return;
    }

    // Store project name
    sessionStorage.setItem('currentProject', JSON.stringify({
        name: projectName,
        createdAt: new Date().toISOString()
    }));

    // Hide form, show terminal
    document.getElementById('quickStartForm').style.display = 'none';
    document.getElementById('terminalContainer').style.display = 'block';

    // Initialize terminal session
    initTerminalSession();
});

// Initialize terminal session with hardcoded planning flow
function initTerminalSession() {
    sessionId = 'planning-' + Date.now();
    const terminalDiv = document.getElementById('terminal');
    const terminalInput = document.getElementById('terminalInput');
    const sendBtn = document.getElementById('sendBtn');

    // Hardcoded planning conversation
    setTimeout(() => {
        appendMessage('agent', 'Hello! I\'m your coding agent. Let\'s plan your project together.');
    }, 500);

    setTimeout(() => {
        appendMessage('agent', 'What would you like to build?');
        enableInput();
    }, 1500);

    // Handle send button
    sendBtn.addEventListener('click', () => sendMessage());

    // Handle enter key
    terminalInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !terminalInput.disabled) {
            sendMessage();
        }
    });
}

function sendMessage() {
    const terminalInput = document.getElementById('terminalInput');
    const message = terminalInput.value.trim();

    if (!message) return;

    // Display user message
    appendMessage('user', message);
    terminalInput.value = '';
    messageCount++;

    // Disable input while "thinking"
    disableInput();

    // Hardcoded responses based on message count
    setTimeout(() => {
        let response;

        if (messageCount === 1) {
            response = 'Great! That sounds like an interesting project. What are the main features you want to include?';
        } else if (messageCount === 2) {
            response = 'Perfect! I have a good understanding of what you want. Do you have any specific technology preferences?';
        } else if (messageCount === 3) {
            response = 'Excellent! I\'ll create a detailed plan based on our conversation. Click "Continue to Plan" when you\'re ready to review it.';
            enableContinueButton();
        } else {
            response = 'Got it! Feel free to add more details, or continue to see the plan.';
        }

        appendMessage('agent', response);
        enableInput();
    }, 1000 + Math.random() * 500);
}

function appendMessage(type, text) {
    const terminalDiv = document.getElementById('terminal');
    const messageDiv = document.createElement('div');
    messageDiv.className = `terminal-message ${type}`;

    const prefix = type === 'agent' ? '🤖 Agent: ' : '👤 You: ';
    messageDiv.textContent = prefix + text;

    terminalDiv.appendChild(messageDiv);
    terminalDiv.scrollTop = terminalDiv.scrollHeight;
}

function enableInput() {
    const terminalInput = document.getElementById('terminalInput');
    const sendBtn = document.getElementById('sendBtn');

    terminalInput.disabled = false;
    sendBtn.disabled = false;
    terminalInput.focus();
}

function disableInput() {
    const terminalInput = document.getElementById('terminalInput');
    const sendBtn = document.getElementById('sendBtn');

    terminalInput.disabled = true;
    sendBtn.disabled = true;
}

function enableContinueButton() {
    const continueBtn = document.getElementById('continueBtn');
    continueBtn.disabled = false;

    continueBtn.addEventListener('click', () => {
        // Navigate to plan review screen
        window.location.href = 'review.html';
    });
}

// Auto-focus project name input
document.getElementById('projectName').focus();
