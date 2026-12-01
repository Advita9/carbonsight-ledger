# CarbonSight 🌱

### Carbon-Aware Agentic AI Orchestration Platform

**Make AI inference measurable, optimizable, and sustainable.**

CarbonSight is an enterprise-oriented AI orchestration layer designed to reduce the computational, monetary, and environmental cost of generative AI inference.

Rather than treating every prompt as an independent request to an LLM, CarbonSight introduces an optimization lifecycle around AI inference—analyzing prompts, reducing unnecessary tokens, reusing semantically similar responses, planning execution, and routing requests to the appropriate model tier.

> **The core idea:** The most sustainable inference is the inference you don't need to perform—and when inference is necessary, it should use no more compute than the task requires.

---

## 🚀 Overview

As generative AI adoption scales, inference becomes a growing source of computational cost, latency, and energy consumption.

Most AI applications optimize for response quality and speed while overlooking opportunities to:

- Eliminate redundant inference through semantic caching
- Reduce prompt complexity and unnecessary tokens
- Allocate reasoning effort according to task requirements
- Select appropriately sized models
- Track and visualize AI resource consumption

CarbonSight introduces an **agentic optimization layer** that intelligently manages the lifecycle of an AI request.

The platform is designed for organizations building AI-powered applications that want greater control over inference efficiency, operational cost, and sustainability.

---

## 💡 What CarbonSight Does

CarbonSight transforms a conventional prompt-response interaction into an optimized execution pipeline.

| Capability | Purpose |
|---|---|
| Prompt Intelligence | Understand request complexity and identify optimization opportunities |
| R-EcoWrite | Rewrite prompts to reduce redundancy and token consumption |
| Semantic Caching | Reuse responses to semantically similar requests |
| Adaptive Model Routing | Select the appropriate model tier for the task |
| Eco-Plan | Generate structured execution plans for complex queries |
| Thinking Budget | Control reasoning and response-generation effort |
| Carbon Analytics | Estimate and visualize energy and emissions impact |

---

## ✨ Key Features

### 1. ♻️ Carbon-Aware Model Routing

Different requests require different levels of reasoning.

CarbonSight's planned adaptive routing engine evaluates requests based on:

- Task complexity
- Risk and reliability requirements
- Latency preferences
- Quality requirements
- Estimated execution cost

It then selects the lowest-cost model tier capable of handling the task.

#### Planned model hierarchy

| Tier | Model | Intended workload |
|---|---|---|
| 🟢 Micro | Amazon Nova Micro | Classification, simple queries, lightweight tasks |
| 🟡 Lite | Amazon Nova Lite | Standard queries and moderate reasoning |
| 🔴 Pro | Amazon Nova Pro | Complex reasoning and demanding tasks |

The routing architecture is designed to prevent unnecessary escalation to larger models.

**Current prototype:** The routing architecture is being demonstrated using a single Groq-hosted inference model due to model-access constraints. Multi-model adaptive inference using Nova Micro, Lite, and Pro is planned for the MVP.

---

### 2. 🧠 Semantic Caching

CarbonSight identifies semantically similar requests and reuses previous responses rather than performing redundant inference.

The pipeline:

1. Generates a semantic representation of the incoming request.
2. Searches for similar previously processed prompts.
3. Evaluates similarity against a configurable threshold.
4. Returns a cached response when appropriate.
5. Executes inference only when no suitable response exists.

#### Benefits

- Reduced redundant inference
- Lower latency
- Reduced compute consumption
- Potential reduction in inference costs and emissions

Cache hits bypass the generation stage entirely.

---

### 3. ✍️ R-EcoWrite — Prompt Optimization Agent

R-EcoWrite optimizes prompts before execution.

It identifies:

- Redundant instructions
- Unnecessary verbosity
- Ambiguous phrasing
- Repeated contextual information

The agent rewrites prompts while attempting to preserve their original intent.

**Design principle:** The user's original prompt remains visible, while optimization occurs internally.

The system can expose the optimized prompt and estimated token savings to maintain transparency.

---

### 4. 🎯 Prompt Coach

Prompt Coach provides pre-execution guidance without requiring a full inference request.

It evaluates:

- Prompt clarity
- Redundancy
- Structure
- Potential token inefficiency

It suggests improvements before the user submits a request.

The objective is to reduce unnecessary inference while improving the quality of user inputs.

---

### 5. 🗺️ Eco-Plan — Structured Execution Planning

For more complex tasks, CarbonSight can generate a structured execution plan before generating the final answer.

The plan:

- Breaks a task into manageable steps
- Establishes an execution sequence
- Makes reasoning structure visible
- Helps constrain unnecessary generation

This creates a more controlled execution process for complex queries.

---

### 6. ⚡ Thinking Budget

CarbonSight's thinking-budget layer is designed to control the amount of reasoning and output allocated to each request.

Instead of allowing unrestricted generation, execution policies can allocate bounded reasoning and token budgets based on the task.

This helps avoid over-generation for simple requests while preserving adequate reasoning for complex ones.

---

### 7. 📊 Carbon Analytics

CarbonSight provides an interface for visualizing the resource implications of AI usage.

The interface is designed to expose:

- Estimated energy consumption
- Estimated carbon emissions
- Estimated energy and emissions avoided
- Cache utilization
- Prompt optimization savings
- Model-tier usage
- Historical consumption trends

> **Prototype disclaimer:** Carbon and energy metrics displayed in the hackathon prototype are estimates/simulated values intended to demonstrate the optimization and analytics workflow. They should not be interpreted as directly measured hardware energy consumption or independently verified emissions data.

---

## 🏗️ Architecture

### High-Level System Architecture

```mermaid
flowchart TD
    A[User Request] --> B[React Frontend]

    B --> C[CarbonSight API]
    C --> D[AWS Lambda Orchestration]

    D --> E[Prompt Intelligence Layer]

    E --> F[Prompt Coach]
    E --> G[R-EcoWrite]
    E --> H[Eco-Plan]

    F --> I[Execution Pipeline]
    G --> I
    H --> I

    I --> J[Semantic Embedding]
    J --> K{Cache Match?}

    K -->|Yes| L[Cached Response]
    K -->|No| M[Execution Policy]

    M --> N[Complexity and Risk Assessment]
    N --> O[Adaptive Routing]

    O --> P[Nova Micro]
    O --> Q[Nova Lite]
    O --> R[Nova Pro]

    P --> S[Inference Layer]
    Q --> S
    R --> S

    S --> T[Quality Verification]
    T --> U[Response]

    U --> V[Carbon Analytics]
    V --> B

    K -->|Cache Hit| V

    W[(DynamoDB Semantic Cache)] <--> K
```

### Prototype Inference Architecture

The current hackathon prototype uses a single inference model through Groq to ensure reliable execution within the demonstration environment.

```mermaid
flowchart LR
    A[Prompt] --> B[CarbonSight Optimization Pipeline]

    B --> C[Prompt Optimization]
    B --> D[Semantic Cache]
    B --> E[Execution Planning]

    C --> F[Inference Layer]
    D -->|Cache Miss| F
    E --> F

    F --> G[Single Groq-hosted Model]

    G --> H[Response]
    H --> I[Estimated Carbon Metrics]
```

### Planned MVP Routing Architecture

```mermaid
flowchart TD
    A[Incoming Request] --> B[Request Analysis]

    B --> C[Complexity Assessment]
    B --> D[Risk Assessment]
    B --> E[Latency / Quality Requirements]

    C --> F[Execution Policy Engine]
    D --> F
    E --> F

    F --> G{Model Tier}

    G -->|Simple| H[Nova Micro]
    G -->|Moderate| I[Nova Lite]
    G -->|Complex / High Risk| J[Nova Pro]

    H --> K[Inference]
    I --> K
    J --> K

    K --> L[Quality Verification]

    L --> M{Quality Sufficient?}

    M -->|Yes| N[Return Response]
    M -->|No| O[Escalation Policy]

    O --> J
```

---

## 🔬 How the Optimization Pipeline Works

```mermaid
flowchart TD
    A[User Prompt] --> B{Prompt Coach Enabled?}

    B -->|Yes| C[Clarity and Redundancy Analysis]
    B -->|No| D[Continue]

    C --> D

    D --> E{R-EcoWrite Enabled?}

    E -->|Yes| F[Prompt Optimization]
    E -->|No| G[Original Prompt]

    F --> H[Execution Request]
    G --> H

    H --> I{Eco-Plan Required?}

    I -->|Yes| J[Generate Execution Plan]
    I -->|No| K[Continue]

    J --> K

    K --> L[Semantic Cache Lookup]

    L --> M{Cache Hit?}

    M -->|Yes| N[Reuse Response]
    M -->|No| O[Execution Policy]

    O --> P[Model Routing]
    P --> Q[Inference]

    Q --> R[Quality Verification]
    R --> S[Response]

    N --> T[Analytics]
    S --> T
```

---

## 🧩 Technology Stack

### Frontend

| Technology | Role |
|---|---|
| React | Interactive application interface |
| Vite | Frontend development and build tooling |
| Tailwind CSS | Styling and UI design |
| JavaScript | Frontend application logic |
| Recharts / UI visualizations | Carbon and usage analytics |

### Backend & Orchestration

| Technology | Role |
|---|---|
| Python | Backend agent and orchestration logic |
| AWS Lambda | Serverless execution environment |
| API Gateway | HTTP API access |
| Agent-based architecture | Modular optimization pipeline |

### AI & Inference

| Technology | Role |
|---|---|
| Groq API | Current prototype inference provider |
| Amazon Bedrock | Planned MVP model orchestration |
| Amazon Nova Micro | Planned lightweight inference tier |
| Amazon Nova Lite | Planned balanced inference tier |
| Amazon Nova Pro | Planned high-capability inference tier |
| Embeddings | Semantic similarity and caching |

### Data & Infrastructure

| Technology | Role |
|---|---|
| Amazon DynamoDB | Semantic cache and persistence |
| AWS CloudWatch | Logging and monitoring |
| AWS Lambda | Backend deployment |
| AWS API Gateway | Backend endpoint exposure |

### Development

| Technology | Role |
|---|---|
| Git & GitHub | Version control |
| Kiro | Spec-driven development and agent coordination |
| Vercel | Frontend deployment |

---

## 🧪 Prototype vs Planned MVP

CarbonSight distinguishes between the working hackathon prototype and its planned production-oriented MVP.

| Capability | Prototype | Planned MVP |
|---|---|---|
| User-facing AI interface | ✅ Implemented | Enhanced |
| Backend orchestration | ✅ Implemented | Production hardening |
| Prompt Coach | 🟡 Prototype implementation | Improved analysis and calibration |
| R-EcoWrite | 🟡 Prototype implementation | Evaluation-driven optimization |
| Eco-Plan | 🟡 Prototype implementation | More robust planning and execution |
| Semantic caching | 🟡 Prototype pipeline | Persistent, evaluated semantic caching |
| Inference | ✅ Single Groq-hosted model | Multi-model provider abstraction |
| Adaptive routing | 🟡 Routing architecture / prototype logic | Actual Micro/Lite/Pro model selection |
| Nova Micro / Lite / Pro | 🔜 Planned | Integrated inference tiers |
| Quality-based escalation | 🔜 Planned enhancement | Implemented routing and verification |
| Carbon metrics | 🟡 Estimated / simulated | Calibrated, validated accounting |
| Carbon forecasting | 🟡 Extensible module | Validated forecasting |
| Historical analytics | 🟡 Prototype UI | Persistent organization-level analytics |
| ESG reporting | 🔜 Planned | Enterprise reporting workflows |
| Enterprise dashboards | 🔜 Planned | Multi-user and organization-level dashboards |

### Current Prototype

The current prototype demonstrates the end-to-end CarbonSight optimization concept through:

- A working user interface
- Backend request orchestration
- Prompt optimization workflows
- Execution-planning capabilities
- Semantic-cache pipeline
- Live AI inference
- Carbon analytics visualization
- Agent-oriented modular architecture

Due to model-access constraints during development, live inference currently uses a single Groq-hosted model.

Energy and carbon metrics shown in the prototype are illustrative estimates and are not direct physical measurements.

### Planned MVP

The MVP will transition the prototype toward a real adaptive AI orchestration platform by introducing:

- Multi-model inference using Amazon Nova Micro, Lite, and Pro
- Complexity-aware routing between model tiers
- Risk-aware routing and execution policies
- Quality-based escalation
- More robust semantic caching
- Persistent analytics
- Calibrated energy and carbon estimation
- Organization-level AI usage analytics
- ESG reporting capabilities

---

## 🖥️ Product Interface

CarbonSight's interface is designed around transparency.

### Model & Efficiency Indicator

The interface visually communicates execution efficiency.

| Indicator | Intended meaning |
|---|---|
| 🟢 Green | Lightweight or optimized execution |
| 🟡 Yellow | Moderate-complexity execution |
| 🔴 Red | Higher-complexity execution |

The current prototype indicator represents the optimization state and simulated tiering where applicable; the planned MVP will tie this to actual model selection.

### Cached Responses

When a response is served from semantic cache:

- A cache indicator is displayed
- Redundant inference is avoided
- Estimated savings are surfaced

### Prompt Optimization

When R-EcoWrite is enabled:

- The original prompt is preserved
- The optimized prompt can be inspected
- Estimated token savings are displayed

### Prompt Coach

Prompt Coach is designed to help users improve their prompt before execution without requiring a full generation request.

### Carbon Tooltips

The interface provides contextual information about:

- Execution model/provider
- Cache status
- Estimated energy usage
- Estimated CO₂ emissions
- Estimated savings

---


## 📁 Repository Structure

```text
carbonsight-round1/
│
├── carbonsight-backend/
│   │
│   ├── lambda_function.py
│   ├── bedrock_client.py
│   ├── carbon_agent.py
│   ├── carbon_forecast_agent.py
│   ├── coach_agent.py
│   ├── eco_rewrite_agent.py
│   ├── eco_plan_agent.py
│   ├── embedding_agent.py
│   ├── routing_agent.py
│   ├── thinking_agent.py
│   ├── execution_policy.py
│   ├── dynamo_cache.py
│   ├── similarity.py
│   └── utils.py
│
├── carbonsight-frontend/
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── CarbonTooltip.jsx
│   │   │   ├── OptimizedChip.jsx
│   │   │   ├── PromptSuggestor.jsx
│   │   │   ├── CarbonForecastPanel.jsx
│   │   │   ├── Navbar.jsx
│   │   │   └── Sidebar.jsx
│   │   │
│   │   └── App.jsx
│   │
│   ├── public/
│   ├── index.html
│   ├── tailwind.config.js
│   └── vite.config.js
│
└── README.md
```

---

## 🔌 API Endpoints

| Endpoint | Description |
|---|---|
| `/ask` | Main AI request endpoint |
| `/optimize` | Prompt optimization |
| `/coach` | Prompt coaching and efficiency suggestions |
| `/plan` | Structured execution planning |
| `/forecast` | Carbon usage forecasting |

---

## ⚙️ Running the Frontend Locally

### Prerequisites

- Node.js
- npm

### Installation

```bash
cd carbonsight-frontend
npm install
```

### Development Server

```bash
npm run dev
```

Vite will start the development server and provide a local URL.

---

## ☁️ Backend Deployment

The backend is deployed using AWS Lambda and exposed through API Gateway.

The current backend architecture includes:

- AWS Lambda-based orchestration
- API Gateway endpoints
- DynamoDB-backed cache infrastructure
- AI inference integrations

Local backend development and deployment require the appropriate AWS credentials, environment variables, and model-provider access.

**Never commit API keys, credentials, or environment files to GitHub.**

---

## 🌍 Sustainability Philosophy

CarbonSight treats sustainability as an optimization constraint—not merely a dashboard metric.

Its design principles are:

1. **Avoid unnecessary inference**  
   Reuse existing results when possible.

2. **Reduce token consumption**  
   Optimize prompts before execution.

3. **Use appropriately sized models**  
   Avoid excessive compute for simple tasks.

4. **Control reasoning effort**  
   Allocate computation according to task complexity.

5. **Make impact visible**  
   Expose efficiency and estimated resource consumption.

6. **Preserve user experience**  
   Optimization should not come at the expense of useful responses.

---

## 🔭 Roadmap

### Phase 1 — Hackathon Prototype

- [x] AI orchestration interface
- [x] Backend API
- [x] Agent-oriented architecture
- [x] Prompt optimization workflow
- [x] Prompt Coach
- [x] Structured planning
- [x] Semantic caching pipeline
- [x] Carbon analytics interface
- [x] Live inference

### Phase 2 — Adaptive Inference MVP

- [ ] Amazon Nova Micro / Lite / Pro integration
- [ ] Adaptive model selection
- [ ] Complexity-based execution policy
- [ ] Risk-aware routing
- [ ] Quality verification and escalation
- [ ] Improved semantic-cache evaluation
- [ ] Calibrated carbon estimation

### Phase 3 — Enterprise AI Sustainability

- [ ] Organization-wide analytics
- [ ] Historical AI usage tracking
- [ ] Team-level efficiency insights
- [ ] ESG reporting workflows
- [ ] AI usage heatmaps
- [ ] Carbon forecasting
- [ ] Enterprise policy controls

---

## 🏆 Hackathon Context

CarbonSight was developed as part of an AWS-sponsored generative AI hackathon.

The project explores how agentic AI orchestration and AWS infrastructure can help make generative AI applications more efficient, measurable, and sustainable.

The focus extends beyond simply measuring AI's environmental impact—to actively reducing unnecessary inference through optimization, reuse, and intelligent execution policies.

---

## 🛠️ Development Approach

CarbonSight was developed using a spec-first approach with Kiro to coordinate agent responsibilities, feature requirements, data flows, and implementation tasks.

Separate specifications were developed for:

- Prompt optimization
- Execution planning
- Prompt coaching
- Model routing
- Dashboard capabilities

This helped maintain modularity and consistency while rapidly developing the prototype.

---

## 👩‍💻 Author

**Advita Shrivastava**

Built for the AWS ImpactX – Generative AI Innovate & Build Challenge.

---

## 📄 License

Add your project's license here.
