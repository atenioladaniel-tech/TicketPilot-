
# TicketPilot – Support Ticket Triage Agent

## Overview
TicketPilot is a simple AI-powered customer support agent that helps customers check their order delivery status using natural language.

## Features
- Answers customer questions about orders.
- Uses Gemini AI function calling.
- Retrieves order information from a mock Python database.
- Provides order status and delivery dates.
- Handles unknown order IDs with an "Order not found" response.

## Technologies Used
- Python
- Google Gemini API
- Google GenAI SDK
- Python-dotenv

## How It Works
1. A customer enters an order-related question.
2. Gemini interprets the question.
3. Gemini decides when to call the Python lookup function.
4. Python searches the mock order database.
5. The result is returned to Gemini.
6. Gemini generates a customer-friendly response.

## Setup Instructions

1. Install Python.
2. Install the required packages:

   `pip install google-genai python-dotenv`

3. Create a `.env` file in the project folder.
4. Add your Gemini API key:

   `GEMINI_API_KEY=your_api_key_here`

5. Run the application:

   `python main.py`

## Testing
- Known order IDs return their correct order information.
- Unknown order IDs return "Order not found."
- Gemini uses function calling to retrieve order information.

## Security
The API key is stored in a local `.env` file and excluded from Git using `.gitignore`.

## Project
TicketPilot – Week 1 AI Engineer Technical Internship.
