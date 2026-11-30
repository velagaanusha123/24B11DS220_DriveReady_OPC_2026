# Day 6 - Smart Grocery Shopping Assistant

## Project Overview

The Smart Grocery Shopping Assistant is an AI-powered chatbot developed to make grocery shopping easier and more convenient. It allows customers to check product availability, calculate grocery bills, get product information, and place grocery orders through natural conversations.

This project was developed as part of the Day 6 Agentic AI task. It extends the previous grocery assistant by adding structured data extraction, custom tools, workflow management, and Google Sheets integration.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq API
- ChromaDB
- Pydantic
- Google Colab
- Google Sheets
- CSV

## Features

### 1. Custom Grocery Tools

The assistant uses custom tools to perform grocery-related operations.

- **Calculate Bill:** Calculates the total price based on the selected product and quantity.
- **Check Product:** Checks whether a grocery product is available and provides its price.
- **Check Store Information:** Provides available information about store timings and delivery.
- **Log Order:** Saves confirmed grocery orders.

### 2. Structured Data Validation

Pydantic is used to define and validate grocery order details, including:

- Customer name
- Product name
- Quantity
- Unit
- Additional notes

It also checks that the entered quantity is greater than zero.

### 3. Order Information Extraction

The assistant uses the Groq language model and Pydantic output parser to extract structured grocery order details from normal customer messages.

For example:

"My name is Anusha. I want 2 kg rice and 1 litre milk."

The system extracts the customer name, products, quantities, and units.

### 4. Google Sheets Integration

Google Sheets is used to store confirmed grocery orders. If Google Sheets is unavailable, the application can use a CSV file as an alternative storage option.

### 5. RAG with ChromaDB

ChromaDB is used as a vector database to store grocery-related information.

The assistant retrieves relevant information from the knowledge base before answering product and shopping-related questions.

### 6. AI Agent with Tools

A LangChain agent connects the Groq language model with the available grocery tools. It selects the appropriate tool depending on the customer's request.

### 7. Conversational Memory

LangGraph's InMemorySaver is used to maintain conversation history. This allows the assistant to remember previous messages within the same conversation.

### 8. LangGraph Workflow

A LangGraph workflow is implemented to classify customer messages into different categories:

- Price-related requests
- Grocery order requests
- Product and store information requests
- Other messages

Based on the detected intent, the request is passed to the grocery assistant for processing.

### 9. Error Handling and Testing

The application includes validation and testing for different situations, such as:

- Invalid product names
- Negative or zero quantities
- Missing order details
- Unconfirmed orders
- Questions outside the available knowledge base

Tool calls and model responses are also inspected to understand how the agent processes requests.

## Grocery Product Catalogue

The assistant currently supports the following grocery products:

| Product | Price |
|---|---:|
| Rice | ₹60/kg |
| Sugar | ₹45/kg |
| Milk | ₹30/litre |
| Bread | ₹40/packet |
| Eggs | ₹7/piece |
| Apples | ₹120/kg |
| Tomatoes | ₹35/kg |
| Potatoes | ₹30/kg |
| Oil | ₹150/litre |

## How to Run the Project

1. Open the project notebook in Google Colab.
2. Install the required Python packages.
3. Add the Groq API key as `GROQ_API_KEY` in Colab Secrets.
4. Run the notebook.
5. Authorize Google Sheets access if prompted.
6. Start interacting with the Smart Grocery Shopping Assistant.

## Example Questions

- What is the price of 2 kg rice?
- How much will 3 litres of oil cost?
- Is milk available?
- What grocery products do you sell?
- My name is Anusha. I want 2 kg rice and 1 litre milk.
- What is my name?
- I want to place a grocery order.

## Learning Outcomes

Through this task, I learned how to create custom tools using LangChain, validate structured data using Pydantic, extract information from natural language, integrate Google Sheets, and build AI workflows using LangGraph.

I also gained practical experience with ChromaDB, conversational memory, tool calling, and error handling.

## Conclusion

The Day 6 task helped me extend my Smart Grocery Shopping Assistant with more advanced agentic AI features. By combining language models, custom tools, structured data, memory, and workflow management, the assistant can handle different grocery shopping requests in a more organized way.