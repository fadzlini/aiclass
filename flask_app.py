from flask import Flask, request, jsonify, render_template_string
import google.generativeai as genai
import requests
from datetime import datetime, timedelta
import json

app = Flask(__name__)

# Configure Gemini API
GOOGLE_API_KEY = "AIzaSyDTkiIC078D9-W0a14hiKBW_BmS9l9iJrI"
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize the model
try:
    model = genai.GenerativeModel('models/gemini-2.5-flash')
    print("Successfully initialized model: models/gemini-2.5-flash")
except Exception as e:
    print(f"Failed to initialize model: {str(e)}")
    print("Available models:")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
    exit(1)

# Market Data API Configuration
MARKET_API_URL = "https://api.bursamarketplace.com"  # Replace with actual Bursa API if available

# Sample market data (in a real app, fetch this from an API)
def get_market_data():
    # This is a mock function - replace with actual API call
    return {
        'market_status': 'OPEN',
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'indices': [
            {'name': 'FBMKLCI', 'value': 1600.50, 'change': 12.34, 'percent_change': 0.78},
            {'name': 'FBM100', 'value': 11250.20, 'change': 45.67, 'percent_change': 0.41},
            {'name': 'FBM70', 'value': 14500.30, 'change': -23.45, 'percent_change': -0.16},
        ],
        'top_gainers': [
            {'symbol': 'TENAGA', 'price': 11.20, 'change': 0.45, 'percent_change': 4.19},
            {'symbol': 'MAYBANK', 'price': 9.10, 'change': 0.25, 'percent_change': 2.83},
            {'symbol': 'CIMB', 'price': 6.75, 'change': 0.15, 'percent_change': 2.27},
        ],
        'top_losers': [
            {'symbol': 'PCHEM', 'price': 6.50, 'change': -0.30, 'percent_change': -4.41},
            {'symbol': 'MAXIS', 'price': 3.90, 'change': -0.15, 'percent_change': -3.70},
            {'symbol': 'DIGI', 'price': 4.20, 'change': -0.10, 'percent_change': -2.33},
        ]
    }

@app.route('/')
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Bursa Malaysia Dashboard with AI Insights</title>
        <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
            .market-up { color: #10B981; }
            .market-down { color: #EF4444; }
            .market-unchanged { color: #6B7280; }
            .card { transition: transform 0.2s; }
            .card:hover { transform: translateY(-2px); }
            #stockChart { max-height: 400px; }
        </style>
    </head>
    <body class="bg-gray-50">
        <div class="min-h-screen">
            <!-- Header -->
            <header class="bg-blue-700 text-white p-4 shadow-md">
                <div class="container mx-auto flex justify-between items-center">
                    <h1 class="text-2xl font-bold">Bursa Malaysia Dashboard</h1>
                    <div class="text-sm">
                        <span id="marketStatus" class="inline-block px-2 py-1 bg-green-500 rounded-full">Market Open</span>
                        <span id="lastUpdated" class="ml-2">Last updated: Loading...</span>
                    </div>
                </div>
            </header>

            <!-- Main Content -->
            <main class="container mx-auto p-4">
                <!-- Market Indices -->
                <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                    <div class="bg-white p-4 rounded-lg shadow-md card">
                        <h2 class="text-lg font-semibold mb-2">FBM KLCI</h2>
                        <div class="flex justify-between items-end">
                            <span class="text-2xl font-bold">1,600.50</span>
                            <span class="market-up">+12.34 (0.78%)</span>
                        </div>
                    </div>
                    <div class="bg-white p-4 rounded-lg shadow-md card">
                        <h2 class="text-lg font-semibold mb-2">FBM 100</h2>
                        <div class="flex justify-between items-end">
                            <span class="text-2xl font-bold">11,250.20</span>
                            <span class="market-up">+45.67 (0.41%)</span>
                        </div>
                    </div>
                    <div class="bg-white p-4 rounded-lg shadow-md card">
                        <h2 class="text-lg font-semibold mb-2">FBM 70</h2>
                        <div class="flex justify-between items-end">
                            <span class="text-2xl font-bold">14,500.30</span>
                            <span class="market-down">-23.45 (-0.16%)</span>
                        </div>
                    </div>
                </div>

                <!-- Chart Section -->
                <div class="bg-white p-4 rounded-lg shadow-md mb-6">
                    <h2 class="text-xl font-semibold mb-4">Market Overview</h2>
                    <div class="h-80">
                        <canvas id="stockChart"></canvas>
                    </div>
                </div>

                <!-- Top Gainers & Losers -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                    <!-- Top Gainers -->
                    <div class="bg-white p-4 rounded-lg shadow-md">
                        <h2 class="text-xl font-semibold mb-4 text-green-600">Top Gainers</h2>
                        <div class="space-y-3">
                            <div class="flex justify-between items-center p-2 hover:bg-gray-50 rounded">
                                <div>
                                    <span class="font-medium">TENAGA</span>
                                    <span class="text-sm text-gray-500 ml-2">Tenaga Nasional</span>
                                </div>
                                <div class="text-right">
                                    <div class="font-medium">RM 11.20</div>
                                    <span class="market-up text-sm">+0.45 (4.19%)</span>
                                </div>
                            </div>
                            <!-- More gainers will be populated by JavaScript -->
                        </div>
                    </div>

                    <!-- Top Losers -->
                    <div class="bg-white p-4 rounded-lg shadow-md">
                        <h2 class="text-xl font-semibold mb-4 text-red-600">Top Losers</h2>
                        <div class="space-y-3">
                            <div class="flex justify-between items-center p-2 hover:bg-gray-50 rounded">
                                <div>
                                    <span class="font-medium">PCHEM</span>
                                    <span class="text-sm text-gray-500 ml-2">Petronas Chemicals</span>
                                </div>
                                <div class="text-right">
                                    <div class="font-medium">RM 6.50</div>
                                    <span class="market-down text-sm">-0.30 (-4.41%)</span>
                                </div>
                            </div>
                            <!-- More losers will be populated by JavaScript -->
                        </div>
                    </div>
                </div>

                <!-- AI Insights -->
                <div class="bg-white p-4 rounded-lg shadow-md mb-6">
                    <h2 class="text-xl font-semibold mb-4">AI Market Insights</h2>
                    <div id="aiInsights" class="p-4 bg-blue-50 rounded">
                        <p class="text-gray-700">Analyzing market trends and providing insights...</p>
                    </div>
                </div>

                <!-- Chat Interface -->
                <div class="bg-white p-4 rounded-lg shadow-md">
                    <h2 class="text-xl font-semibold mb-4">Ask AI About the Market</h2>
                    <div id="chat" class="border border-gray-200 rounded p-4 h-64 overflow-y-auto mb-4"></div>
                    <div class="flex gap-2">
                        <input type="text" id="user_input" placeholder="Ask me about the market..." 
                               class="flex-1 p-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                               onkeypress="if(event.key === 'Enter') sendMessage()">
                        <button onclick="sendMessage()" 
                                class="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded transition">
                            Send
                        </button>
                    </div>
                </div>
            </main>
        </div>
        <script>
            // Initialize Chart
            document.addEventListener('DOMContentLoaded', function() {
                // Sample data for the chart
                const ctx = document.getElementById('stockChart').getContext('2d');
                const labels = Array.from({length: 30}, (_, i) => {
                    const d = new Date();
                    d.setDate(d.getDate() - (29 - i));
                    return d.toLocaleDateString('en-MY', {month: 'short', day: 'numeric'});
                });
                
                new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: labels,
                        datasets: [{
                            label: 'FBM KLCI',
                            data: Array.from({length: 30}, (_, i) => 1550 + Math.sin(i/3) * 50 + Math.random() * 30),
                            borderColor: '#3B82F6',
                            tension: 0.3,
                            fill: false
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'top',
                            },
                            tooltip: {
                                mode: 'index',
                                intersect: false,
                            }
                        },
                        scales: {
                            y: {
                                beginAtZero: false
                            }
                        }
                    }
                });

                // Update market data
                updateMarketData();
                setInterval(updateMarketData, 60000); // Update every minute

                // Get AI insights
                getAIInsights();
            });

            async function updateMarketData() {
                try {
                    const response = await fetch('/api/market-data');
                    const data = await response.json();
                    
                    // Update market status
                    document.getElementById('marketStatus').textContent = data.market_status === 'OPEN' ? 'Market Open' : 'Market Closed';
                    document.getElementById('marketStatus').className = `inline-block px-2 py-1 rounded-full ${
                        data.market_status === 'OPEN' ? 'bg-green-500' : 'bg-red-500'
                    }`;
                    
                    // Update last updated time
                    document.getElementById('lastUpdated').textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
                    
                    // Here you would update other elements with the market data
                    // For now, we're using static data in the HTML
                } catch (error) {
                    console.error('Error fetching market data:', error);
                }
            }

            async function getAIInsights() {
                try {
                    const response = await fetch('/api/ai-insights');
                    const data = await response.json();
                    document.getElementById('aiInsights').innerHTML = `<p class="text-gray-700">${data.insights}</p>`;
                } catch (error) {
                    console.error('Error getting AI insights:', error);
                    document.getElementById('aiInsights').innerHTML = 
                        '<p class="text-red-500">Unable to load market insights. Please try again later.</p>';
                }
            }

            function addMessage(role, content) {
                const chat = document.getElementById('chat');
                const message = document.createElement('div');
                message.className = `p-3 mb-2 rounded-lg max-w-3/4 ${
                    role === 'user' ? 'bg-blue-100 ml-auto' : 'bg-gray-100 mr-auto'
                }`;
                message.textContent = content;
                chat.appendChild(message);
                chat.scrollTop = chat.scrollHeight;
            }

            async function sendMessage() {
                const userInput = document.getElementById('user_input');
                const message = userInput.value.trim();
                if (!message) return;

                addMessage('user', message);
                userInput.value = '';

                // Show typing indicator
                const chat = document.getElementById('chat');
                const typingIndicator = document.createElement('div');
                typingIndicator.id = 'typing';
                typingIndicator.className = 'p-3 mb-2 rounded-lg bg-gray-100 mr-auto max-w-3/4';
                typingIndicator.innerHTML = '<div class="flex space-x-1 items-center">' +
                    '<div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0ms"></div>' +
                    '<div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 150ms"></div>' +
                    '<div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 300ms"></div>' +
                    '</div>';
                chat.appendChild(typingIndicator);
                chat.scrollTop = chat.scrollHeight;

                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ message: message })
                    });
                    
                    const data = await response.json();
                    
                    // Remove typing indicator
                    const typingElement = document.getElementById('typing');
                    if (typingElement) {
                        chat.removeChild(typingElement);
                    }
                    
                    // Add the response
                    addMessage('assistant', data.response);
                    chat.scrollTop = chat.scrollHeight;
                } catch (error) {
                    console.error('Error:', error);
                    const typingElement = document.getElementById('typing');
                    if (typingElement) {
                        chat.removeChild(typingElement);
                    }
                    addMessage('assistant', '⚠️ Sorry, I encountered an error. Please try again.');
                    chat.scrollTop = chat.scrollHeight;
                }
            }
        </script>
    </body>
    </html>
    """

# API endpoint to get market data
@app.route('/api/market-data')
def market_data():
    return jsonify(get_market_data())

# API endpoint to get AI insights about the market
@app.route('/api/ai-insights')
def ai_insights():
    try:
        # Get market data
        market_data = get_market_data()
        
        # Prepare market summary for the AI
        market_summary = f"""
        Market Status: {market_data['market_status']}
        
        Market Indices:
        """
        for index in market_data['indices']:
            market_summary += f"{index['name']}: {index['value']} "
            if index['change'] >= 0:
                market_summary += f"(▲ {index['change']} {index['percent_change']}%)\n"
            else:
                market_summary += f"(▼ {abs(index['change'])} {index['percent_change']}%)\n"
        
        # Generate insights using Gemini
        prompt = f"""You are a financial analyst providing insights on the Malaysian stock market.
        
        Here's the current market data:
        {market_summary}
        
        Provide a brief (2-3 sentence) analysis of the current market conditions, focusing on key trends and notable movements.
        Keep the tone professional but accessible to retail investors.
        """
        
        response = model.generate_content(prompt)
        return jsonify({'insights': response.text})
    except Exception as e:
        print(f"Error generating AI insights: {str(e)}")
        return jsonify({
            'insights': "Our AI is currently analyzing the latest market data. Please check back in a moment for insights."
        })

# Chat endpoint for user questions
@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message', '')
        
        # Add context about the market to the user's question
        market_context = ""
        try:
            market_data = get_market_data()
            market_context = f"\n\nCurrent Market Context:\n"
            for index in market_data['indices']:
                market_context += f"{index['name']}: {index['value']} "
                if index['change'] >= 0:
                    market_context += f"(▲ {index['change']} {index['percent_change']}%)\n"
                else:
                    market_context += f"(▼ {abs(index['change'])} {index['percent_change']}%)\n"
        except Exception as e:
            print(f"Error getting market data for chat: {str(e)}")
        
        # Generate response with market context
        prompt = f"""You are a helpful assistant for the Bursa Malaysia stock market dashboard.
        The user is asking: {user_message}
        
        {market_context}
        
        Provide a clear, concise response. If the question is about stocks or the market, 
        include relevant data points from the market context when possible.
        If you don't know the answer, say so rather than making something up.
        """
        
        response = model.generate_content(prompt)
        return jsonify({'response': response.text})
    except Exception as e:
        print(f"Error in chat: {str(e)}")
        return jsonify({'response': f"Sorry, I encountered an error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)