AI-Powered Blog Generation Agent
An AI-powered blog writing agent built with LangGraph, LangChain,
Streamlit, Tavily Search, and an LLM. It takes a topic, determines
whether web research is needed, creates a structured writing plan,
generates blog sections, and combines them into a Markdown article.

The workflow is designed to support different research modes, parallel
section generation, and persistent execution state.
Features
- Topic-based blog generation: Enter a topic and generate a
  structured blog article.
- Research-aware workflow: Supports closed-book, hybrid, and
  open-book generation modes.
- Web research: Uses Tavily to gather relevant web evidence when
  research is required.
- Structured planning: Creates a blog outline with section goals,
  key points, and writing targets.
- Parallel section generation: Uses LangGraph's fan-out workflow
  to generate sections.
- Content aggregation: Combines generated sections into a complete
  Markdown article.
- Persistent workflow state: Uses SQLite checkpointing to preserve
  graph execution state.
- Streamlit interface: Provides a simple interface for generating
  and accessing blog content.
- Markdown output: Saves generated articles as .md files.
Tech Stack
  Technology      Purpose
  Python          Core programming language
LangGraph       Workflow orchestration and state management
LangChain       LLM integration and components
Tavily Search   Web research and evidence gathering
Streamlit       User interface
SQLite          Graph checkpoint persistence
Markdown        Generated blog output
How It Works
             User enters a topic
                     |
                     v
              Research decision
                     |
          +----------+----------+
          |          |          |
          v          v          v
       Closed      Hybrid    Open-book
       book        research   research
          |          |          |
          +----------+----------+
                     |
                     v
              Gather evidence
                     |
                     v
               Create plan
                     |
                     v
          Generate blog sections
              (parallel workers)
                     |
                     v
             Combine sections
                     |
                     v
             Final Markdown
                     |
                     v
              Save blog file
The workflow can skip web research when the selected mode or routing
decision does not require it.
Project Structure
ai-powered-blog-generation-agent/
│
├── blog_gen.py          # Streamlit application
├── bwa_backend.py       # LangGraph workflow and backend
├── blog.db              # SQLite checkpoint database (created locally)
├── generated_blogs/     # Generated Markdown articles
├── .env                 # API keys (create locally; do not commit)
├── .gitignore
├── requirements.txt
└── README.md
File names may differ if you have renamed your local project files.
Requirements
- Python 3.10 or later (use the Python version compatible with your
  installed dependencies).
- A configured LLM provider and valid API credentials.
- A Tavily API key for web-research functionality.
- Internet access for hosted LLM and search API requests.
Installation and Setup
1. Clone the repository
git clone https://github.com/AbhinandanKumar887/ai-powered-blog-generation-agent.git
2. Navigate to the project directory
cd ai-powered-blog-generation-agent
3. Create and activate a virtual environment
python -m venv myenv
On Windows PowerShell:
myenv\Scripts\Activate.ps1
4. Install dependencies
pip install -r requirements.txt
If you do not have a requirements.txt yet, install the packages used
by the project. For example:
pip install streamlit langchain langgraph langchain-openai langchain-tavily langgraph-checkpoint-sqlite python-dotenv
Your exact dependency list may vary depending on the LLM provider and
package versions used in your code.
5. Configure environment variables
Create a .env file in the project root and add the credentials
required by your configuration.

For an Ollama Cloud-compatible OpenAI endpoint and Tavily, the file may
look like:
OLLAMA_API_KEY=your_ollama_api_key
TAVILY_API_KEY=your_tavily_api_key
Use the environment variable names expected by your code. If you
configure a different LLM provider, add that provider's API key instead.
- Ollama: https://ollama.com/
- Tavily: https://tavily.com/
Security: Never upload .env, API keys, or private credentials to
GitHub.
6. Run the application
streamlit run blog_gen.py
Output
Generated blog articles are saved as Markdown files in the
generated_blogs/ directory (as configured in the application).

You can open the .md files using:
- Visual Studio Code
- GitHub
- Any Markdown editor
Key Concepts Demonstrated
- Building stateful AI workflows with LangGraph.
- Conditional routing based on research requirements.
- Web-grounded content generation using Tavily.
- Structured output and blog planning.
- Parallel execution using LangGraph worker nodes and Send.
- Combining parallel results into an ordered final output.
- Saving workflow state with SQLite checkpointing.
Future Improvements
- Add support for exporting blogs to PDF and DOCX.
- Add more LLM provider options.
- Improve source attribution and citation validation.
- Add user authentication and saved project history.
- Deploy the application online.
- Add automated tests for workflow nodes and routing.
