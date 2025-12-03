// Configuration
const API_KEY = 'AIzaSyDTkiIC078D9-W0a14hiKBW_BmS9l9iJrI';
const API_URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent';

// DOM Elements
const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const sendButton = document.getElementById('send-button');

// Add message to chat
function addMessage(content, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message');
    messageDiv.classList.add(isUser ? 'user-message' : 'assistant-message');
    messageDiv.textContent = content;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typing';
    typingDiv.innerHTML = '<span></span><span></span><span></span>';
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Hide typing indicator
function hideTypingIndicator() {
    const typing = document.getElementById('typing');
    if (typing) {
        typing.remove();
    }
}

// Call Gemini API
async function callGeminiAPI(prompt) {
    try {
        const response = await fetch(`${API_URL}?key=${API_KEY}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                contents: [{
                    parts: [{
                        text: prompt
                    }]
                }]
            })
        });

        if (!response.ok) {
            throw new Error(`API request failed: ${response.status}`);
        }

        const data = await response.json();
        return data.candidates?.[0]?.content?.parts?.[0]?.text || 'Sorry, I could not process your request.';
    } catch (error) {
        console.error('Error calling Gemini API:', error);
        return 'Sorry, there was an error processing your request. Please try again.';
    }
}

// Handle user input
async function handleUserInput() {
    const userMessage = userInput.value.trim();
    if (!userMessage) return;

    // Add user message to chat
    addMessage(userMessage, true);
    userInput.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    // Disable input while waiting for response
    userInput.disabled = true;
    sendButton.disabled = true;

    try {
        // Get response from Gemini
        const response = await callGeminiAPI(userMessage);
        
        // Remove typing indicator and show response
        hideTypingIndicator();
        addMessage(response);
    } catch (error) {
        hideTypingIndicator();
        addMessage('Error: Could not get a response. Please try again.');
    } finally {
        // Re-enable input
        userInput.disabled = false;
        sendButton.disabled = false;
        userInput.focus();
    }
}

// Event Listeners
sendButton.addEventListener('click', handleUserInput);

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleUserInput();
    }
});

// Initial focus on input
userInput.focus();

// Add welcome message
window.addEventListener('load', () => {
    addMessage('Hello! I\'m Gemini. How can I assist you today?');
});
