## LangGraph Project 1

This project implements a multi-agent system using LangGraph, a framework for building and orchestrating AI workflows. The system consists of a parent orchestrator and three subgraphs: Finance, HR, and IT.

### Project Structure

- `parent_orchestrator/`: Contains the parent orchestrator logic and graph.
- `subgraph_finance/`: Implements the Finance subgraph.
- `subgraph_hr/`: Implements the HR subgraph.
- `subgraph_it/`: Implements the IT subgraph.

### Key Components

1. **Parent Orchestrator**
   - Routes user requests to appropriate subgraphs based on content.
   - Handles interrupts and resumes based on user input.

2. **Subgraphs**
   - Finance: Processes financial requests.
   - HR: Handles human resources requests.
   - IT: Manages IT-related requests.

### Usage

1. Install this code either by zip or using the link and running this code on your terminal:

   ```bash
   git clone <github-link>
   ```

2. It is recommended to create a virtual environment for this and activate it.
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install all the dependencies needed
   ```bash 
   pip install -r requirements.txt
   ```

4. This project uses Gemini and therefore, it needs a Gemini API key. Add a .env file and add the API key over there.
   ```bash
   in .env file:
   GOOGLE_API_KEY=your_google_api_key
   ```

5. In your terminal, run this command and follow along:
   ```bash
   python3 cli_app.py
   ```
### Example Workflow

1. User submits a request to the parent orchestrator.
2. The orchestrator routes the request to the appropriate subgraph.
3. The subgraph processes the request and may pause for human approval.
4. The orchestrator handles the pause and prompts for user input.
5. The user provides input, which resumes the subgraph.
6. The subgraph completes its task and returns the result.

### Technologies Used

- LangGraph
- LangChain
- Google Generative AI
- SQLite for state persistence

