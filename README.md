# AI Shopping Assistant

An intelligent, multi-agent shopping assistant built with **Python, LangChain, LangGraph, Groq, Pydantic, and SQLite**.

The application understands natural-language shopping requirements, searches a product catalogue, compares products, analyzes customer reviews, calculates weighted recommendation scores, and presents recommendations for human approval.

It also supports conversational follow-up requests, remembers user preferences, and allows users to revise recommendations before approving them.

---

## 1. Project Overview

The AI Shopping Assistant helps users make informed purchasing decisions based on their requirements and priorities.

Instead of manually comparing products, users can enter requests such as:

> Find laptops under $1000. I need good battery life and microphone quality. Battery life is 70% important and microphone quality is 30% important.

The application:

1. Extracts the shopping requirements from natural language.
2. Identifies the product category, budget, priorities, and feature weights.
3. Searches the product catalogue.
4. Compares matching products.
5. Analyzes available customer reviews.
6. Calculates weighted recommendation scores.
7. Ranks products based on the calculated scores.
8. Explains the recommendation with feature-level details.
9. Requests human approval.
10. Allows users to revise their requirements and generate updated recommendations.

The application supports multiple shopping sessions and follow-up requests within a persistent conversation.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| LangChain | LLM integration and tool calling |
| LangGraph | Multi-agent workflow orchestration |
| Groq | Large language model inference |
| Pydantic | Structured data models and validation |
| Pandas | Product catalogue data processing |
| SQLite | Persistent workflow state and conversation memory |
| Streamlit | Interactive web-based user interface |
| JSON | Product review dataset |
| CSV | Product catalogue |

---

## 3. Project Architecture

The application uses a multi-agent architecture orchestrated by LangGraph.

### High-level architecture

```text
                  USER REQUEST
                       |
                       v
             PRODUCT SEARCH AGENT
                       |
              Extract Requirements
              Validate Search Criteria
              Search Product Catalogue
                       |
                       v
              COMPARISON AGENT
                       |
              Compare Specifications
              Analyze Customer Reviews
                       |
                       v
            RECOMMENDATION AGENT
                       |
              Calculate Feature Scores
              Apply Feature Weights
              Rank Matching Products
                       |
                       v
               HUMAN APPROVAL
                       |
                +------+------+
                |             |
              APPROVE       REVISE
                |             |
                v             v
             COMPLETE    REVISION AGENT
                              |
                              v
                       PRODUCT SEARCH
                              |
                       Updated Results
```

LangGraph manages the workflow state, node execution, conditional routing, human interruptions, and workflow resumption.

---

## 4. Project Structure

```text
ai_shopping_assistant/
│
├── agents/
│   ├── product_search.py
│   ├── comparison.py
│   ├── recommendation.py
│   └── review_analyzer.py
│
├── tools/
│   └── catalogue_tool.py
│
├── models/
│   └── schemas.py
│
├── workflow/
│   ├── graph.py
│   └── state.py
│
├── data/
│   ├── products.csv
│   └── reviews.json
│
├── main_workflow.py
├── streamlit_app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── test_catalogue.py
├── test_comparison.py
├── test_feature_weights.py
├── test_groq.py
├── test_product_search.py
├── test_recommendation_edge_cases.py
├── test_recommendation_validation.py
├── test_recommendation_weights.py
├── test_recommendation.py
└── test_review_analyzer.py
```

**Note:** `shopping_memory.sqlite` is generated at runtime to persist LangGraph workflow checkpoints. It is excluded from Git using `.gitignore`.

## Test Files

The project includes the following test files:

| Test File | Purpose |
|---|---|
| `test_catalogue.py` | Tests product catalogue search functionality |
| `test_comparison.py` | Tests product comparison functionality |
| `test_feature_weights.py` | Tests feature-weight extraction and handling |
| `test_groq.py` | Tests Groq LLM connectivity |
| `test_product_search.py` | Tests natural-language product search and criteria extraction |
| `test_recommendation_edge_cases.py` | Tests recommendation edge cases |
| `test_recommendation_validation.py` | Tests recommendation input validation |
| `test_recommendation_weights.py` | Tests weighted recommendation calculations |
| `test_recommendation.py` | Tests product recommendation functionality |
| `test_review_analyzer.py` | Tests product review analysis |

## Git Configuration

The project includes a `.gitignore` file to prevent unnecessary or sensitive files from being committed to the Git repository.

It excludes:

- Python virtual environment folders (`venv/`, `.venv/`)
- Environment variables and API keys (`.env`)
- Python cache files (`__pycache__/`, `*.pyc`)
- SQLite databases (`*.sqlite`, `*.db`)
- Test cache and coverage files
- IDE configuration files
- Temporary files and logs

The `.gitignore` file itself is committed to Git so that the exclusion rules are shared with anyone working on the project.

## 5. Core Components

### 5.1 Product Search Agent

File: `agents/product_search.py`

Responsible for understanding the user's shopping requirements.

It uses an LLM with structured output to extract:

- Product category
- Maximum budget
- Important product features
- Feature importance percentages

Example input:

```text
Find laptops under $1000.
I need good battery life and microphone quality.
Battery life is 70% important and microphone quality is 30% important.
```

Extracted criteria:

```python
{
    "category": "laptops",
    "max_budget": 1000,
    "priorities": [
        "battery_hours",
        "microphone_quality"
    ],
    "feature_weights": {
        "battery_hours": 70,
        "microphone_quality": 30
    }
}
```

**Preference handling**

The agent also supports conversational follow-up requests.

For example:

Initial request:

```text
Find laptops under $1000.
I need good battery life and microphone quality.
```

Follow-up request:

```text
Now find laptops under $800.
```

The system remembers the category and priorities while updating the budget.

When the user changes priorities without supplying new weights, previous feature weights are cleared and default equal weighting is applied.

When new feature weights are supplied, they replace the previously stored weights.

### 5.2 Catalogue Search Tool

File: `tools/catalogue_tool.py`

Searches the product catalogue stored in:

`data/products.csv`

The catalogue search uses:

- Product category
- Maximum budget
- User priorities

It returns matching products that satisfy the search requirements.

The tool is integrated with LangChain and can be invoked by the Product Search Agent.

### 5.3 Comparison Agent

File: `agents/comparison.py`

Compares matching products using their available specifications.

Examples of comparison attributes:

- Battery life
- Microphone quality
- Noise cancellation
- Comfort
- Product rating
- Price

The agent also invokes the Review Analyzer to incorporate customer feedback into the comparison.

### 5.4 Review Analyzer Agent

File: `agents/review_analyzer.py`

Analyzes product reviews from:

`data/reviews.json`

It identifies:

- Positive feedback (pros)
- Negative feedback (cons)
- Contradictory opinions
- Overall sentiment
- Review summary
- Number of reviews analyzed

Supported sentiment categories:

```text
positive
mixed
negative
insufficient_data
```

The review analyzer uses only the supplied review snippets.

**Important design decision:** Review feedback is displayed separately and does not directly influence the numerical recommendation score. Numerical scores are calculated using catalogue specifications.

### 5.5 Recommendation Agent

File: `agents/recommendation.py`

Calculates product scores using weighted feature-based scoring.

The recommendation engine supports:

- Higher-is-better features
- Lower-is-better features
- Custom feature weights
- Missing specification handling
- Normalized feature scores
- Weighted contributions
- Product ranking
- Strengths and weaknesses
- Recommendation explanations

#### Higher-is-better features

Examples:

```python
HIGHER_IS_BETTER = {
    "battery_hours",
    "microphone_quality",
    "microphone_noise_cancellation",
    "noise_cancellation",
    "comfort",
    "rating"
}
```

#### Lower-is-better features

```python
LOWER_IS_BETTER = {
    "price"
}
```

#### Weighted scoring formula

Each feature is normalized to a score between 0 and 100.

The weighted contribution is calculated as:

```text
Weighted Contribution =
    Normalized Score × Feature Weight / 100
```

The final product score is:

```text
Final Product Score =
    Sum of all Weighted Contributions
```

Example:

User priorities:

- Battery life: 70%
- Microphone quality: 30%

Product specifications:

- Battery life: 14 hours
- Microphone quality: 3

Normalized scores:

- Battery life: 100
- Microphone quality: 0

Calculation:

```text
Battery Contribution = 100 × 70 / 100 = 70

Microphone Contribution = 0 × 30 / 100 = 0

Final Score = 70 + 0 = 70
```

Final recommendation score:

```text
70/100
```

#### Missing specification handling

Missing specifications are not automatically treated as zero.

If a product does not have a value for a requested feature:

1. The missing feature is excluded from that product's calculation.
2. The remaining feature weights are adjusted proportionally.
3. The final score is calculated using the available features.

This avoids unfairly penalizing products because of incomplete catalogue information.

#### Feature-level explanations

Every product recommendation includes:

- Actual specification value
- Normalized score
- Applied feature weight
- Weighted contribution

This makes the recommendation transparent and explainable.

---

## 6. Pydantic Data Models

File: `models/schemas.py`

Pydantic provides structured models and validation throughout the application.

Important models include:

| Model | Responsibility |
|---|---|
| SearchCriteria | Validated user search requirements |
| PartialSearchCriteria | Extracted fields from a follow-up request |
| Product | Product catalogue information |
| SearchResult | Product search results and extracted criteria |
| ReviewAnalysis | Structured customer review analysis |
| ProductComparison | Individual product comparison |
| ComparisonResult | Comparison results |
| FeatureScore | Individual feature scoring details |
| ProductRecommendation | Product score, strengths, and weaknesses |
| RecommendationResult | Final recommendation and product ranking |

### Feature weight validation

Feature weights are validated using Pydantic field validators.

Validation rules:

- Each weight must be greater than zero.
- Each weight must not exceed 100.
- All feature weights must total 100%.

For example:

Valid:

```python
{
    "battery_hours": 70,
    "microphone_quality": 30
}
```

Invalid:

```python
{
    "battery_hours": 80,
    "microphone_quality": 30
}
```

The second example is rejected because the weights total 110%.

---

## 7. LangGraph Workflow

Files:

- `workflow/state.py`
- `workflow/graph.py`

LangGraph coordinates the agents and maintains shared workflow state.

### Workflow state

The `ShoppingState` TypedDict maintains:

- Original/latest user request
- Search results
- Comparison results
- Recommendation results
- Product category
- Maximum budget
- Priorities
- Feature weights
- Approval decision
- Revision request
- Workflow status
- Error information

### Workflow nodes

The workflow contains nodes for:

1. Product search
2. Product comparison
3. Product recommendation
4. Human approval
5. Revision processing

### Conditional routing

The graph routes execution based on the current workflow status.

Examples:

```text
Products Found
     |
     v
Comparison
     |
     v
Recommendation
     |
     v
Human Approval
     |
     +---- Approve ----> Complete
     |
     +---- Revise -----> Product Search
```

The graph also handles situations where no matching products are found or an error occurs.

### Revision handling

Users can request changes such as:

```text
Increase battery life importance to 80%
and microphone quality to 20%.
```

The revision is passed back through the Product Search Agent.

The search, comparison, and recommendation stages run again using the updated requirements.

Previous comparison and recommendation results are cleared before the new workflow execution to prevent stale results.

---

## 8. Human-in-the-Loop Approval

The application uses LangGraph's `interrupt()` functionality.

After generating the recommendation, the workflow pauses and asks the user to choose:

```text
Do you approve the recommendation?

Enter approve or revise:
```

Supported actions:

**Approve**

- Records the approval decision.
- Marks the workflow as completed.
- Ends the current recommendation workflow.

**Revise**

- Requests updated requirements.
- Sends the revision back to product search.
- Recalculates comparisons and recommendations.
- Displays the updated recommendation for another approval decision.

This creates a human-in-the-loop recommendation system rather than automatically finalizing decisions.

---

## 9. Persistent Conversation Memory

The project uses SQLite with LangGraph checkpointing.

Main implementation:

```python
from langgraph.checkpoint.sqlite import SqliteSaver
```

Database:

```text
shopping_memory.sqlite
```

A consistent `thread_id` is used to maintain the same conversation state across follow-up requests.

The application uses:

- SQLite for persistent checkpoint storage.
- LangGraph checkpointing for workflow state.
- `JsonPlusSerializer` for serializing structured Pydantic objects.

This allows the application to remember previous search preferences and resume interrupted workflows.

---

## 10. Streamlit Web Application

File: `streamlit_app.py`

The project includes a Streamlit-based web interface that allows users to interact with the AI Shopping Assistant through a browser instead of entering requests in the terminal.

### User interface functionality

The Streamlit application provides:

- A shopping requirements text area where users enter natural-language requests.
- A **Find Products** button to start the LangGraph shopping workflow.
- An extracted search criteria section showing the product category, maximum budget, priorities, and feature weights.
- Expandable product comparison sections showing product details, specifications, and available review analysis.
- A product ranking table showing rank, product ID, product name, price, and recommendation score.
- Expandable feature breakdowns for each ranked product, including actual values, normalized scores, applied weights, weighted contributions, strengths, and weaknesses.
- A final recommendation section highlighting the recommended product, product ID, price, and recommendation score.
- An explanation describing why the product received the highest weighted score.
- Human-in-the-loop approval and revision controls.

### Streamlit and LangGraph integration

The Streamlit interface calls `build_shopping_graph()` and runs the same LangGraph workflow used by the command-line application. It uses `st.session_state` to retain the current user request, workflow result, and conversation thread ID during the browser session.

The application configures LangGraph checkpointing with `SqliteSaver`, `JsonPlusSerializer`, and the `shopping_memory.sqlite` database. This supports persistence and resumption of interrupted workflows.

### Human approval and revision in the interface

When the graph reaches its approval interrupt, Streamlit displays an approval prompt with two actions:

- **Approve Recommendation** resumes the graph with `Command(resume="approve")`.
- **Revise Recommendation** resumes the graph with `Command(resume="revise")`, then displays a text area for the user to enter revised requirements.

Submitting a revision resumes the graph with the revision text. The workflow then performs the updated search, comparison, and recommendation before requesting approval again.

### Run the Streamlit application

Activate the project's virtual environment, install the requirements if needed, and start Streamlit:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local URL printed in the terminal (normally `http://localhost:8501`) in a browser. The port may differ if the default port is already in use.

The terminal-based application remains available through `main_workflow.py`.

---

## 11. Product Catalogue and Review Data

### Product catalogue

File:

`data/products.csv`

The catalogue contains product information such as:

- Product ID
- Product name
- Brand
- Category
- Price
- Battery hours
- Microphone quality
- Comfort
- Noise cancellation
- Product rating

The current catalogue supports these categories:

- Headphones
- Laptops
- Smartphones
- Smartwatches

### Customer reviews

File:

`data/reviews.json`

Contains review snippets associated with product IDs.

The Review Analyzer uses these snippets to identify positive and negative customer experiences.

---

## 12. Running the Application

### Prerequisites

- Python installed
- Groq API key
- Internet connection for LLM inference
- Required Python packages

### Step 1: Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 2: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 3: Configure environment variables

Create a `.env` file in the project root.

```text
GROQ_API_KEY=your_groq_api_key
```

Use your actual API key locally. Do not commit `.env` to GitHub.

### Step 4: Run the terminal application (optional)

```powershell
python main_workflow.py
```

### Step 5: Run the Streamlit web application

```powershell
streamlit run streamlit_app.py
```

Open the local URL shown in the terminal (normally `http://localhost:8501`) in your browser.

### Step 6: Enter a shopping request

Example:

```text
Find laptops under $1000.
I need good battery life and microphone quality.
Battery life is 70% important and microphone quality is 30% important.
```

The terminal and Streamlit applications display the extracted requirements, product comparisons, product rankings, feature-level scores, recommendation explanation, and approval prompt. In Streamlit, these results are organized into browser sections and expandable panels.

### Step 7: Approve or revise

Enter:

```text
approve
```

or:

```text
revise
```

If you select `revise`, enter the updated shopping requirements.

### Step 8: Exit the terminal application

```text
quit
```

---

## 13. Example Application Output

Example request:

```text
Find laptops under $1000.
I need good battery life and microphone quality.
Battery life is 70% important and microphone quality is 30% important.
```

Extracted requirements:

```text
===== EXTRACTED SEARCH CRITERIA =====

Category: laptops
Maximum Budget: $1000.00

Priorities:
['battery_hours', 'microphone_quality']

Feature Weights:
battery_hours: 70.0%
microphone_quality: 30.0%
```

Example recommendation:

```text
===== FINAL RECOMMENDATION =====

Recommended Product: LiteBook Air
Price: $649.00
Score: 70.0
```

Feature breakdown:

```text
Battery Hours:
    Actual Value: 14.0
    Normalized Score: 100.0/100
    Weight: 70.0%
    Weighted Contribution: 70.0

Microphone Quality:
    Actual Value: 3.0
    Normalized Score: 0.0/100
    Weight: 30.0%
    Weighted Contribution: 0.0
```

The final score is calculated from the weighted catalogue specifications.

*Example output is based on the current sample catalogue and test results.*

---

## 14. Testing and Validation

The project includes testing for recommendation calculations and edge cases.

Important scenarios tested include:

### Recommendation scoring

- Normal weighted scoring
- Higher-is-better features
- Lower-is-better features
- Missing specifications
- Equal feature scores
- Different feature weights

### Input validation

- Unsupported feature names
- Negative feature weights
- Zero feature weights
- Feature weights exceeding 100%
- Feature weights not totaling 100%

### Workflow validation

- Successful product search
- No products found
- Recommendation generation
- Human approval
- Human revision
- Updated recommendation after revision
- Follow-up requests with remembered preferences
- Resetting old weights when priorities change

Run individual tests using:

```powershell
python test_recommendation.py
```

```powershell
python test_recommendation_edge_cases.py
```

Test filenames may differ depending on the final contents of the `tests` directory.

---

## 15. Key Design Decisions

### Explainable recommendations

The application does not simply return a product name.

It explains how every feature contributes to the final score, allowing users to understand why a product ranked higher.

### Missing data is handled explicitly

Missing specifications are excluded from scoring rather than automatically receiving a zero.

### Reviews are separate from numerical scoring

Customer feedback provides additional context but does not change the catalogue-based numerical scores.

### User preferences are remembered

Follow-up requests can reuse earlier preferences without requiring users to repeat every requirement.

### Human approval is required

The system pauses before finalizing a recommendation and allows users to request changes.

### Modular multi-agent architecture

Each agent has a specific responsibility, making the application easier to maintain, test, and extend.

---

## 16. Future Enhancements

Potential improvements include:

1. Integrate real-time product information from online retailers.
2. Add product images and purchase links.
3. Expand the catalogue with more products and specifications.
4. Add advanced product comparison tables.
5. Improve review sentiment and contradiction analysis.
6. Add user profiles and multiple shopping sessions.
7. Enhance the existing Streamlit interface with richer product cards, filters, and visual comparisons.
8. Add additional recommendation strategies.
9. Add recommendation confidence and data completeness indicators.
10. Integrate more product categories and external data sources.

---

## 17. Conclusion

The AI Shopping Assistant demonstrates how multiple AI agents can collaborate to solve a practical problem.

It combines natural-language understanding, structured extraction, catalogue search, product comparison, review analysis, weighted recommendation scoring, conversational memory, and human-in-the-loop workflow orchestration.

The project demonstrates practical applications of:

- LangChain
- LangGraph
- Groq LLM integration
- Pydantic structured validation
- Tool calling
- Multi-agent orchestration
- Persistent workflow state
- Explainable recommendation systems
- Human-in-the-loop AI

**The goal is to build an AI shopping assistant that does more than find products: it understands user preferences, explains its recommendations, remembers context, and gives users control over the final decision.**
#   A I _ S h o p p i n g _ A s s i s t a n t  
 