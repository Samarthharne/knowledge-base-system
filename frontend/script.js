const API_BASE_URL = 'http://localhost:8000';

let conversationId = null;
let selectedFile = null;

// DOM Elements
const fileInput = document.getElementById('fileInput');
const fileName = document.getElementById('fileName');
const uploadBtn = document.getElementById('uploadBtn');
const uploadStatus = document.getElementById('uploadStatus');
const chatInput = document.getElementById('chatInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');
const documentsUl = document.getElementById('documentsUl');

// File selection
fileInput.addEventListener('change', (e) => {
    selectedFile = e.target.files[0];
    if (selectedFile) {
        fileName.textContent = selectedFile.name;
        uploadBtn.disabled = false;
    }
});

// Upload document
uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    uploadBtn.disabled = true;
    uploadStatus.textContent = 'Uploading and processing document...';
    uploadStatus.className = 'status-message';

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        // Add timeout to prevent hanging
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000); // 2 minute timeout
        
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData,
            signal: controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Upload failed' }));
            throw new Error(errorData.detail || `Server error: ${response.status}`);
        }

        const data = await response.json();

        uploadStatus.textContent = `✓ ${data.message} (${data.chunks || 0} chunks processed)`;
        uploadStatus.className = 'status-message success';
        chatInput.disabled = false;
        sendBtn.disabled = false;
        loadDocuments();
        
        // Reset file input
        fileInput.value = '';
        fileName.textContent = '';
        selectedFile = null;
        uploadBtn.disabled = true;
    } catch (error) {
        if (error.name === 'AbortError') {
            uploadStatus.textContent = '✗ Error: Upload timeout - file may be too large or server is slow';
        } else {
            uploadStatus.textContent = `✗ Error: ${error.message}`;
        }
        uploadStatus.className = 'status-message error';
        uploadBtn.disabled = false;
        console.error('Upload error:', error);
    }
});

// Send chat message
sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message || sendBtn.disabled) return;

    // Add user message to chat
    addMessage(message, 'user');
    chatInput.value = '';
    sendBtn.disabled = true;
    chatInput.disabled = true;

    // Show loading indicator
    const loadingDiv = addMessage('Thinking...', 'bot');
    const loadingIndicator = document.createElement('div');
    loadingIndicator.className = 'loading';
    loadingDiv.querySelector('.message-content').appendChild(loadingIndicator);

    try {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                conversation_id: conversationId
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Remove loading message
            loadingDiv.remove();
            
            // Add bot response
            const botMessage = addMessage(data.response, 'bot');
            if (data.sources && data.sources.length > 0) {
                const sourcesDiv = document.createElement('div');
                sourcesDiv.className = 'sources';
                sourcesDiv.textContent = `Sources: ${data.sources.join(', ')}`;
                botMessage.querySelector('.message-content').appendChild(sourcesDiv);
            }
            
            conversationId = data.conversation_id;
        } else {
            throw new Error(data.detail || 'Chat failed');
        }
    } catch (error) {
        loadingDiv.remove();
        let errorMsg = error.message;
        if (errorMsg.includes('quota') || errorMsg.includes('429')) {
            errorMsg = '⚠️ Google Gemini API Quota Exceeded\n\nYour Google Gemini API key has exceeded its quota. Please:\n1. Check your usage at Google AI Studio\n2. Wait a bit and try again\n3. Update your API key in .env file if needed';
        }
        addMessage(errorMsg, 'bot');
    } finally {
        sendBtn.disabled = false;
        chatInput.disabled = false;
        chatInput.focus();
    }
}

function addMessage(text, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const p = document.createElement('p');
    p.textContent = text;
    contentDiv.appendChild(p);
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv;
}

async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();

        documentsUl.innerHTML = '';
        
        if (data.documents && data.documents.length > 0) {
            data.documents.forEach(doc => {
                const li = document.createElement('li');
                const docId = doc.document_id || doc.id || '';
                li.innerHTML = `
                    <span>${doc.filename || 'Unknown'}</span>
                    <button class="delete-btn" onclick="deleteDocument('${docId}')">Delete</button>
                `;
                documentsUl.appendChild(li);
            });
        } else {
            documentsUl.innerHTML = '<li style="color: #999;">No documents uploaded yet</li>';
        }
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

async function deleteDocument(documentId) {
    if (!confirm('Are you sure you want to delete this document?')) return;

    try {
        const response = await fetch(`${API_BASE_URL}/documents/${documentId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadDocuments();
        } else {
            const data = await response.json();
            alert(`Error: ${data.detail || 'Failed to delete document'}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Load documents on page load
loadDocuments();

