/**
 * Fly Coding Terminal UI
 * WebSocket-based terminal client for Claude Code interaction
 */

const WS_URL = 'ws://localhost:8000/ws/terminal';
const SESSION_ID = 'default-session'; // Can be dynamic per user/project

class Terminal {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.messageQueue = [];
        this.latencyStart = null;

        // DOM elements
        this.outputDiv = document.getElementById('terminal-output');
        this.inputField = document.getElementById('terminal-input');
        this.statusDot = document.getElementById('status-dot');
        this.statusText = document.getElementById('status-text');

        // Buttons
        this.connectBtn = document.getElementById('connect-btn');
        this.disconnectBtn = document.getElementById('disconnect-btn');
        this.restartBtn = document.getElementById('restart-btn');
        this.clearBtn = document.getElementById('clear-btn');

        this.setupEventListeners();
    }

    setupEventListeners() {
        // Connect button
        this.connectBtn.addEventListener('click', () => this.connect());

        // Disconnect button
        this.disconnectBtn.addEventListener('click', () => this.disconnect());

        // Restart button
        this.restartBtn.addEventListener('click', () => this.restart());

        // Clear button
        this.clearBtn.addEventListener('click', () => this.clearOutput());

        // Input field - send on Enter
        this.inputField.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendInput();
            }
        });
    }

    connect() {
        if (this.isConnected) {
            this.addSystemMessage('Already connected');
            return;
        }

        this.updateStatus('connecting', 'Connecting...');
        this.addSystemMessage('Connecting to terminal server...');

        try {
            this.ws = new WebSocket(`${WS_URL}/${SESSION_ID}`);

            this.ws.onopen = () => {
                this.onConnect();
            };

            this.ws.onmessage = (event) => {
                this.onMessage(event);
            };

            this.ws.onerror = (error) => {
                this.onError(error);
            };

            this.ws.onclose = () => {
                this.onDisconnect();
            };

        } catch (error) {
            this.addErrorMessage(`Failed to connect: ${error.message}`);
            this.updateStatus('disconnected', 'Connection failed');
        }
    }

    disconnect() {
        if (this.ws && this.isConnected) {
            this.ws.close();
            this.addSystemMessage('Disconnecting...');
        }
    }

    restart() {
        if (!this.isConnected) {
            this.addErrorMessage('Not connected to terminal');
            return;
        }

        this.sendMessage({
            type: 'restart'
        });

        this.addSystemMessage('Restarting terminal...');
    }

    onConnect() {
        this.isConnected = true;
        this.updateStatus('connected', 'Connected');
        this.addSystemMessage('✓ Connected to terminal server');

        // Enable/disable buttons
        this.connectBtn.disabled = true;
        this.disconnectBtn.disabled = false;
        this.restartBtn.disabled = false;

        // Focus input
        this.inputField.focus();
    }

    onDisconnect() {
        this.isConnected = false;
        this.updateStatus('disconnected', 'Disconnected');
        this.addSystemMessage('Disconnected from server');

        // Enable/disable buttons
        this.connectBtn.disabled = false;
        this.disconnectBtn.disabled = true;
        this.restartBtn.disabled = true;

        this.ws = null;
    }

    onError(error) {
        console.error('WebSocket error:', error);
        this.addErrorMessage('WebSocket error occurred');
    }

    onMessage(event) {
        // Calculate latency if we're tracking it
        if (this.latencyStart) {
            const latency = Date.now() - this.latencyStart;
            console.log(`Latency: ${latency}ms`);
            this.latencyStart = null;
        }

        try {
            const message = JSON.parse(event.data);

            switch (message.type) {
                case 'output':
                    this.addOutput(message.stream, message.data);
                    break;

                case 'status':
                    this.addStatusMessage(`${message.message}`);
                    break;

                case 'error':
                    this.addErrorMessage(message.message);
                    break;

                default:
                    console.log('Unknown message type:', message);
            }

        } catch (error) {
            console.error('Error parsing message:', error);
            this.addErrorMessage('Failed to parse server message');
        }
    }

    sendInput() {
        const input = this.inputField.value.trim();

        if (!input) {
            return;
        }

        if (!this.isConnected) {
            this.addErrorMessage('Not connected to terminal');
            return;
        }

        // Display the input in the terminal
        this.addLine(`> ${input}`, 'user-input', '#00aaff');

        // Send to server
        this.latencyStart = Date.now(); // Start latency tracking
        this.sendMessage({
            type: 'input',
            data: input
        });

        // Clear input field
        this.inputField.value = '';
    }

    sendMessage(message) {
        if (!this.ws || !this.isConnected) {
            console.error('Cannot send message: not connected');
            return;
        }

        try {
            this.ws.send(JSON.stringify(message));
        } catch (error) {
            console.error('Error sending message:', error);
            this.addErrorMessage('Failed to send message');
        }
    }

    addOutput(stream, data) {
        const color = stream === 'stderr' ? '#ff6b6b' : '#d4d4d4';
        this.addLine(data, stream, color);
    }

    addLine(text, className = '', color = null) {
        const line = document.createElement('div');
        line.className = `terminal-line ${className}`;
        if (color) {
            line.style.color = color;
        }

        // Add timestamp
        const timestamp = document.createElement('span');
        timestamp.className = 'timestamp';
        timestamp.textContent = new Date().toLocaleTimeString();
        line.appendChild(timestamp);

        // Add text content
        const content = document.createElement('span');
        content.textContent = text;
        line.appendChild(content);

        this.outputDiv.appendChild(line);
        this.scrollToBottom();
    }

    addSystemMessage(text) {
        const msg = document.createElement('div');
        msg.className = 'system-message';
        msg.textContent = `[SYSTEM] ${text}`;
        this.outputDiv.appendChild(msg);
        this.scrollToBottom();
    }

    addErrorMessage(text) {
        const msg = document.createElement('div');
        msg.className = 'error-message';
        msg.textContent = `[ERROR] ${text}`;
        this.outputDiv.appendChild(msg);
        this.scrollToBottom();
    }

    addStatusMessage(text) {
        const msg = document.createElement('div');
        msg.className = 'status-message';
        msg.textContent = `[STATUS] ${text}`;
        this.outputDiv.appendChild(msg);
        this.scrollToBottom();
    }

    clearOutput() {
        this.outputDiv.innerHTML = '<div class="system-message">Terminal cleared</div>';
    }

    updateStatus(status, text) {
        this.statusDot.className = `status-dot ${status}`;
        this.statusText.textContent = text;
    }

    scrollToBottom() {
        this.outputDiv.scrollTop = this.outputDiv.scrollHeight;
    }
}

// Initialize terminal when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.terminal = new Terminal();
    console.log('Terminal initialized');

    // Auto-connect on load (optional)
    // setTimeout(() => terminal.connect(), 500);
});
