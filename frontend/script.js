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

// Conversation Elements
const conversationsList = document.createElement('div');
conversationsList.id = 'conversationsList';
conversationsList.style.display = 'none';

// Legal Agents Elements
const agentTabs = document.querySelectorAll('.agent-tab');
const agentActionButtons = document.querySelectorAll('.agent-action-btn');
const agentPanels = document.querySelectorAll('.agent-panel');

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
            documentsUl.innerHTML = '<li style="color: #94A3B8;">No documents uploaded yet</li>';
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

// Legal Agents Functionality
// Tab switching
agentTabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const agentType = tab.getAttribute('data-agent');
        
        // Update active tab
        agentTabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        
        // Update active panel
        agentPanels.forEach(panel => panel.classList.remove('active'));
        document.getElementById(`${agentType}-panel`).classList.add('active');
    });
});

// Agent action buttons
agentActionButtons.forEach(button => {
    button.addEventListener('click', async () => {
        const agentType = button.getAttribute('data-agent');
        await executeAgent(agentType);
    });
});

async function executeAgent(agentType) {
    const resultElement = document.getElementById(`${agentType}-result`);
    const actionButton = document.querySelector(`.agent-action-btn[data-agent="${agentType}"]`);
    
    // Get the currently selected document
    const documentsResponse = await fetch(`${API_BASE_URL}/documents`);
    const documentsData = await documentsResponse.json();
    let documentId = null;
    
    // If there are documents, use the first one (or we could implement document selection)
    if (documentsData.documents && documentsData.documents.length > 0) {
        documentId = documentsData.documents[0].id;
    }
    
    // Show loading state
    resultElement.innerHTML = '<div class="loading"></div>';
    resultElement.className = 'agent-result loading';
    actionButton.disabled = true;
    actionButton.textContent = 'Processing...';
    
    try {
        let endpoint = '';
        switch (agentType) {
            case 'risk-analysis':
                endpoint = '/agents/analyze-risks';
                break;
            case 'key-highlights':
                endpoint = '/agents/extract-highlights';
                break;
            case 'summary':
                endpoint = '/agents/generate-summary';
                break;
            case 'clauses':
                endpoint = '/agents/extract-clauses';
                break;
            default:
                throw new Error('Unknown agent type');
        }
        
        // Add document_id parameter if we have a document
        let url = `${API_BASE_URL}${endpoint}`;
        if (documentId) {
            url += `?document_id=${documentId}`;
        }
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Display result with enhanced formatting
            resultElement.innerHTML = formatAgentResult(data, agentType);
            resultElement.className = 'agent-result success';
        } else {
            throw new Error(data.detail || 'Agent execution failed');
        }
    } catch (error) {
        resultElement.innerHTML = `<pre>Error: ${error.message}</pre>`;
        resultElement.className = 'agent-result error';
        console.error('Agent error:', error);
    } finally {
        actionButton.disabled = false;
        actionButton.textContent = getAgentButtonText(agentType);
    }
}

function formatAgentResult(data, agentType) {
    if (typeof data === 'string') {
        return `<pre>${data}</pre>`;
    }
    
    if (typeof data === 'object') {
        // Handle different agent types with specific formatting
        switch (agentType) {
            case 'risk-analysis':
                return formatRiskAnalysisResult(data);
            case 'key-highlights':
                return formatKeyHighlightsResult(data);
            case 'summary':
                return formatSummaryResult(data);
            case 'clauses':
                return formatClausesResult(data);
            default:
                if (data.result) {
                    return `<pre>${data.result}</pre>`;
                }
                return `<pre>${JSON.stringify(data, null, 2)}</pre>`;
        }
    }
    
    return `<pre>${String(data)}</pre>`;
}

function formatRiskAnalysisResult(data) {
    if (!data.result) return '<pre>No risk analysis data available</pre>';
    
    let html = '<div class="risk-analysis-content">';
    
    // Add confidence badge if available
    if (data.confidence) {
        html += `<div class="confidence-badge">Confidence: ${(data.confidence * 100).toFixed(1)}%</div>`;
    }
    
    // Format risks if they exist
    if (data.result.risks && Array.isArray(data.result.risks)) {
        html += '<h4>Identified Risks:</h4>';
        html += '<ul>';
        data.result.risks.forEach(risk => {
            const riskLevel = risk.level || 'medium';
            const riskClass = riskLevel.toLowerCase();
            html += `<li><span class="risk-badge ${riskClass}">${riskLevel.toUpperCase()}</span> ${risk.description || risk.title || risk}</li>`;
        });
        html += '</ul>';
    } else if (typeof data.result === 'string') {
        html += `<pre>${data.result}</pre>`;
    } else {
        html += `<pre>${JSON.stringify(data.result, null, 2)}</pre>`;
    }
    
    html += '</div>';
    return html;
}

function formatKeyHighlightsResult(data) {
    if (!data.result) return '<pre>No highlights data available</pre>';
    
    let html = '<div class="highlights-content">';
    
    // Add confidence badge if available
    if (data.confidence) {
        html += `<div class="confidence-badge">Confidence: ${(data.confidence * 100).toFixed(1)}%</div>`;
    }
    
    if (data.result.highlights && typeof data.result.highlights === 'object') {
        Object.keys(data.result.highlights).forEach(key => {
            html += `<h4>${key.charAt(0).toUpperCase() + key.slice(1)}:</h4>`;
            if (Array.isArray(data.result.highlights[key])) {
                html += '<ul>';
                data.result.highlights[key].forEach(item => {
                    html += `<li>${item}</li>`;
                });
                html += '</ul>';
            } else {
                html += `<p>${data.result.highlights[key]}</p>`;
            }
        });
    } else if (typeof data.result === 'string') {
        html += `<pre>${data.result}</pre>`;
    } else {
        html += `<pre>${JSON.stringify(data.result, null, 2)}</pre>`;
    }
    
    html += '</div>';
    return html;
}

function formatSummaryResult(data) {
    if (!data.result) return '<pre>No summary data available</pre>';
    
    let html = '<div class="summary-content">';
    
    // Add confidence badge if available
    if (data.confidence) {
        html += `<div class="confidence-badge">Confidence: ${(data.confidence * 100).toFixed(1)}%</div>`;
    }
    
    if (typeof data.result === 'string') {
        html += `<p>${data.result}</p>`;
    } else if (data.result.summary) {
        html += `<p>${data.result.summary}</p>`;
    } else {
        html += `<pre>${JSON.stringify(data.result, null, 2)}</pre>`;
    }
    
    html += '</div>';
    return html;
}

function formatClausesResult(data) {
    if (!data.result) return '<pre>No clauses data available</pre>';
    
    let html = '<div class="clauses-content">';
    
    // Add confidence badge if available
    if (data.confidence) {
        html += `<div class="confidence-badge">Confidence: ${(data.confidence * 100).toFixed(1)}%</div>`;
    }
    
    if (data.result.clauses && Array.isArray(data.result.clauses)) {
        html += '<ul>';
        data.result.clauses.forEach(clause => {
            html += '<li>';
            if (clause.type) {
                html += `<strong>${clause.type}:</strong> `;
            }
            html += clause.description || clause.content || clause;
            html += '</li>';
        });
        html += '</ul>';
    } else if (typeof data.result === 'string') {
        html += `<pre>${data.result}</pre>`;
    } else {
        html += `<pre>${JSON.stringify(data.result, null, 2)}</pre>`;
    }
    
    html += '</div>';
    return html;
}

function getAgentButtonText(agentType) {
    switch (agentType) {
        case 'risk-analysis':
            return 'Analyze Risks';
        case 'key-highlights':
            return 'Extract Highlights';
        case 'summary':
            return 'Generate Summary';
        case 'clauses':
            return 'Analyze Clauses';
        default:
            return 'Execute';
    }
}

// Load documents on page load
loadDocuments();
loadConversations(); // Load conversations on page load

// Function to load conversations
async function loadConversations() {
    try {
        const response = await fetch(`${API_BASE_URL}/conversations`);
        const data = await response.json();
        
        // Create conversations section in the chat area
        const chatContainer = document.querySelector('.chat-container');
        const conversationsSection = document.createElement('div');
        conversationsSection.id = 'conversationsSection';
        conversationsSection.innerHTML = `
            <div class="conversations-header">
                <h3>Previous Conversations</h3>
                <button id="toggleConversations" class="btn btn-primary" style="padding: 5px 10px; font-size: 14px;">Show/Hide</button>
            </div>
            <div id="conversationsList" style="display: none; max-height: 200px; overflow-y: auto; margin-top: 10px;"></div>
        `;
        
        // Insert conversations section before chat messages
        chatContainer.insertBefore(conversationsSection, chatMessages);
        
        // Add event listener for toggle button
        document.getElementById('toggleConversations').addEventListener('click', () => {
            const list = document.getElementById('conversationsList');
            list.style.display = list.style.display === 'none' ? 'block' : 'none';
        });
        
        updateConversationsList(data.conversations);
    } catch (error) {
        console.error('Error loading conversations:', error);
    }
}

function updateConversationsList(conversations) {
    const conversationsList = document.getElementById('conversationsList');
    if (!conversationsList) return;
    
    if (conversations && conversations.length > 0) {
        conversationsList.innerHTML = '';
        conversations.forEach(conv => {
            const convElement = document.createElement('div');
            convElement.className = 'conversation-item';
            convElement.style.cssText = `
                padding: 8px;
                margin: 5px 0;
                background: rgba(255,255,255,0.05);
                border-radius: 8px;
                cursor: pointer;
                border: 1px solid rgba(255,255,255,0.1);
            `;
            
            // Format the date
            const date = new Date(conv.last_message);
            const formattedDate = date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
            
            convElement.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span>Conversation #${conv.conversation_id.substring(0, 8)}...</span>
                    <span style="font-size: 12px; color: #94A3B8;">${formattedDate}</span>
                </div>
                <div style="font-size: 12px; color: #94A3B8; margin-top: 4px;">
                    ${conv.message_count} messages
                </div>
            `;
            
            convElement.addEventListener('click', () => loadConversation(conv.conversation_id));
            conversationsList.appendChild(convElement);
        });
    } else {
        conversationsList.innerHTML = '<div style="color: #94A3B8; font-style: italic; padding: 10px;">No previous conversations</div>';
    }
}

async function loadConversation(conversationId) {
    try {
        // Clear current chat
        chatMessages.innerHTML = '';
        
        // Load conversation history
        const response = await fetch(`${API_BASE_URL}/conversations/${conversationId}`);
        const data = await response.json();
        
        if (data.messages && data.messages.length > 0) {
            // Set the conversation ID
            conversationId = data.conversation_id;
            
            // Add messages to chat
            data.messages.forEach(msg => {
                addMessage(msg.message, 'user');
                addMessage(msg.response, 'bot');
            });
            
            // Show success message
            addMessage('Loaded previous conversation. You can continue chatting!', 'bot');
        } else {
            addMessage('No messages found in this conversation.', 'bot');
        }
    } catch (error) {
        console.error('Error loading conversation:', error);
        addMessage('Error loading conversation: ' + error.message, 'bot');
    }
}
