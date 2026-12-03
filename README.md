# Kinbo AI Sales Agent API

An AI-powered sales assistant backend for an e-commerce store. **Kinbo AI Sales Agent** helps customers discover products, understand product specifications, compare options, and find answers to store-policy questions through a conversational interface.

The project is built with **FastAPI**, **PostgreSQL**, **pgvector**, **Google Gemini**, and the **Model Context Protocol (MCP)**. Docker Compose is used to run the API, database, and embedding service together.

> **Project repository:** [Mahamudul-Hassan-hub/Sales-Agent-Api](https://github.com/Mahamudul-Hassan-hub/Sales-Agent-Api)

---

## Table of Contents

- [Why this project?](#why-this-project)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running with Docker Compose](#running-with-docker-compose)
- [Database Migrations](#database-migrations)
- [API Documentation](#api-documentation)
- [Available AI Tools](#available-ai-tools)
- [MCP Integration](#mcp-integration)
- [Health Checks](#health-checks)
- [Development Commands](#development-commands)
- [Security Notes](#security-notes)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Why this project?

Online stores often receive repetitive questions about product availability, specifications, prices, delivery, returns, refunds, and warranties. Handling every question manually can slow down customer support and make product discovery harder.

This project provides a backend for an AI sales assistant that can:

- Help customers find products based on keywords, categories, and budget.
- Retrieve detailed information about a selected product.
- Answer questions using relevant store-policy information.
- Expose sales capabilities through MCP so compatible AI clients can use them.
- Keep product and knowledge data in a database that can be extended as the store grows.

The goal is to make product discovery and customer support more accessible while reducing repetitive work for store teams.

## Key Features

### Product discovery

- Search the product catalog by keyword.
- Filter products by category.
- Filter products by maximum budget (BDT).
- Return product names, prices, slugs, and stock availability.

### Product information

- Retrieve a product using its slug.
- Provide detailed product specifications and descriptions.
- Include warranty and stock information when available.

### Store-policy knowledge search

- Search policy content for topics such as payment, cash on delivery, EMI, delivery, order status, cancellation, returns, refunds, and warranty.
- Use vector search infrastructure with PostgreSQL and pgvector.
- Retrieve relevant policy sections for the assistant to use in its response.

### AI and MCP integration

- Integrate with Google Gemini for language-model capabilities.
- Provide reusable tools for product search, product details, and policy search.
- Expose the tools, product resources, and a product-comparison prompt through an MCP server using Streamable HTTP.

### Backend and infrastructure

- FastAPI application with API routing and interactive OpenAPI documentation.
- Asynchronous database access with SQLAlchemy and asyncpg.
- Database schema migrations with Alembic.
- Docker Compose services for the API, PostgreSQL/pgvector, and text-embedding inference.

## How It Works

At a high level, a customer asks a question through an application connected to this backend. The AI assistant selects the appropriate tool, the backend retrieves information from the product catalog or policy knowledge base, and the retrieved data is used to formulate a helpful response.

```mermaid
flowchart TD
    A[Customer question] --> B[AI assistant / Gemini]
    B --> C{Select a tool}
    C -->|Product search| D[Product service]
    C -->|Product details| D
    C -->|Policy question| E[Knowledge service]
    D --> F[(PostgreSQL)]
    E --> G[Embedding service]
    G --> H[pgvector search]
    H --> F
    F --> I[Retrieved product or policy data]
    I --> B
    B --> J[Response to customer]
```

The API also exposes an MCP endpoint so MCP-compatible clients can discover and call the sales tools and access product resources.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13+ | Main programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| SQLAlchemy (asyncio) | Asynchronous ORM and database access |
| PostgreSQL 17 | Relational database |
| pgvector | Vector similarity search |
| asyncpg | Async PostgreSQL driver |
| Alembic | Database migrations |
| Google Gemini | Large language model integration |
| Hugging Face Text Embeddings Inference | Embedding service |
| Pydantic Settings | Application configuration |
| MCP | AI-tool and resource integration |
| Docker Compose | Local multi-service environment |
| uv | Python dependency and project management |

## Architecture

The codebase is organized by application responsibilities:

- **API layer:** HTTP routes and request/response handling.
- **Catalog module:** Product schemas, repositories, and business logic.
- **Knowledge module:** Policy content and retrieval/search logic.
- **Chat module:** Tool definitions and tool execution.
- **Integrations:** External language-model and embedding services.
- **Database layer:** Async SQLAlchemy sessions and persistence.
- **MCP layer:** MCP tools, resources, resource templates, and prompts.

This separation makes it easier to maintain individual modules and add new capabilities without placing all application logic in a single file.

## Project Structure

The repository is organized approximately as follows:

```text
Sales-Agent-Api/
├── alembic/                  # Database migration scripts
├── app/
│   ├── api/                  # API routers and endpoints
│   ├── core/                 # Settings, errors, and exception handlers
│   ├── db/                   # Database setup and session management
│   ├── integrations/         # LLM and embedding integrations
│   ├── mcp/                  # MCP server implementation
│   └── modules/
│       ├── catalog/          # Product catalog
│       ├── chat/             # AI tools and tool execution
│       └── knowledge/        # Policy knowledge and retrieval
├── scripts/                  # Database and data utility scripts
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

Some internal files may change as the project evolves.

## Getting Started

### Prerequisites

Install the following before running the project:

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Docker Compose
- A Google Gemini API key
- (Optional, for running outside Docker) Python 3.13+ and [uv](https://docs.astral.sh/uv/)

### 1. Clone the repository

```bash
git clone https://github.com/Mahamudul-Hassan-hub/Sales-Agent-Api.git
cd Sales-Agent-Api
```

### 2. Configure environment variables

Create a `.env` file in the project root. Use the variable names expected by the application configuration and Docker Compose.

Example:

```env
APP_NAME="Kinbo AI Sales Agent"
DEBUG=False

DB_HOST=db
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=sales_agent
DB_SCHEMA=sales_agent

GEMINI_API_KEY=your_gemini_api_key
LLM_MODEL=gemini-3.5-flash-lite

EMBEDDINGS_URL=http://embedder:80
```

**Important:** The values above are a local Docker Compose example. When running the API directly on your host machine, use the host-accessible database and embedding-service addresses instead. The Compose configuration maps PostgreSQL to host port `5433` and the embedding service to host port `8090`, while containers communicate over the Compose network.

Never commit your real `.env` file or API keys to Git.

### 3. Start the services

```bash
docker compose up --build -d
```

Check the service status:

```bash
docker compose ps
```

View API logs:

```bash
docker compose logs -f sales-agent
```

The Compose setup includes:

| Service | Purpose | Host port |
|---|---|---:|
| `sales-agent` | FastAPI application | `8002` |
| `db` | PostgreSQL with pgvector | `5433` |
| `embedder` | Text embedding inference | `8090` |

The API listens on port `8000` inside its container and is exposed on port `8002` on the host by the current Compose configuration.

## Environment Variables

| Variable | Description | Example |
|---|---|---|
| `APP_NAME` | Application display name | `Kinbo AI Sales Agent` |
| `DEBUG` | Debug mode | `False` |
| `DB_HOST` | Database hostname | `db` in Docker |
| `DB_PORT` | Database port | `5432` inside Docker |
| `DB_USER` | PostgreSQL username | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | Set your own |
| `DB_NAME` | Database name | `sales_agent` |
| `DB_SCHEMA` | Application schema | `sales_agent` |
| `GEMINI_API_KEY` | Google Gemini API key | Keep secret |
| `LLM_MODEL` | Gemini model identifier | `gemini-3.5-flash-lite` |
| `EMBEDDINGS_URL` | Embedding service URL | `http://embedder:80` in Docker |

Use the configuration in `app/core/config.py` and `docker-compose.yml` as the source of truth if variable names or defaults change.

## Running with Docker Compose

Useful commands:

```bash
# Start services
docker compose up -d

# Rebuild and start
docker compose up --build -d

# Check service status
docker compose ps

# Follow all logs
docker compose logs -f

# Follow API logs only
docker compose logs -f sales-agent

# Stop services
docker compose down

# Stop services and remove named volumes (this deletes persisted database/cache data)
docker compose down -v
```

## Database Migrations

The project uses Alembic to manage database schema changes.

Run migrations inside the API container:

```bash
docker compose exec sales-agent python -m alembic upgrade head
```

Check the current migration:

```bash
docker compose exec sales-agent python -m alembic current
```

View migration history:

```bash
docker compose exec sales-agent python -m alembic history
```

Generate a migration after changing SQLAlchemy models:

```bash
docker compose exec sales-agent python -m alembic revision --autogenerate -m "describe your change"
```

Review generated migration files before applying them.

## API Documentation

After the API starts, open:

- **Swagger UI:** [http://localhost:8002/docs](http://localhost:8002/docs)
- **ReDoc:** [http://localhost:8002/redoc](http://localhost:8002/redoc)
- **OpenAPI schema:** [http://localhost:8002/openapi.json](http://localhost:8002/openapi.json)

The exact business endpoints are defined by the API routers registered in the application. Use Swagger UI to inspect the current request schemas, response models, and available routes.

### Health endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check whether the API is responding |
| `GET` | `/health/db` | Check database connectivity and pgvector availability |

Example:

```bash
curl http://localhost:8002/health
```

```bash
curl http://localhost:8002/health/db
```

## Available AI Tools

The chat tool layer currently defines the following tools:

| Tool | Purpose | Important inputs |
|---|---|---|
| `search_products` | Search products by keyword and optional filters | `query`, `category`, `max_price` |
| `get_product_details` | Retrieve full details for one product | `slug` |
| `search_policies` | Retrieve relevant store-policy sections | `query` |

### `search_products`

Searches the catalog and returns up to 10 matching products. Supported categories are `phone`, `laptop`, `tablet`, and `accessory`. The `max_price` filter represents the customer's budget in BDT.

### `get_product_details`

Retrieves a product using its slug. Use a slug returned by `search_products`.

### `search_policies`

Searches policy knowledge using hybrid retrieval and returns up to three relevant policy sections.

These tools are designed to help an AI assistant retrieve grounded store information instead of making unsupported claims about products or policies.

## MCP Integration

The project exposes a Model Context Protocol server through the Streamable HTTP endpoint:

```text
http://localhost:8002/mcp
```

The MCP server currently exposes:

- **Tools:** `search_products`, `get_product_details`, and `search_policies`.
- **Resources:** Product catalog entries using the `kinbo://products/` URI scheme.
- **Resource templates:** A template for reading a product by slug.
- **Prompts:** `compare_products`, which guides an MCP client to compare two products.

An MCP-compatible client can connect to this endpoint and discover the available tools, resources, and prompts. Client configuration depends on the MCP application being used.

## Health Checks

Check the API:

```bash
curl http://localhost:8002/health
```

Expected response shape:

```json
{
  "status": "ok",
  "app": "Kinbo AI Sales Agent"
}
```

Check the database and vector extension:

```bash
curl http://localhost:8002/health/db
```

The database health endpoint reports the PostgreSQL version, connection status, and whether the `vector` extension is available.

## Development Commands

If you want to work outside Docker, install dependencies with uv:

```bash
uv sync
```

Run the application locally:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Run Alembic locally:

```bash
uv run python -m alembic upgrade head
```

Local execution requires a reachable PostgreSQL database, a configured Gemini API key, and a reachable embedding service. Make sure your `.env` values point to services accessible from the host.

## Security Notes

- Keep API keys, database passwords, and other secrets in environment variables.
- Do not commit `.env` files or credentials.
- Use strong passwords outside local development.
- Restrict database and service ports in production.
- Add authentication, authorization, rate limiting, and request validation appropriate to your deployment before exposing the API publicly.
- Review logs to ensure that secrets and sensitive customer information are not written to them.

## Roadmap

Potential next steps for the project include:

- Add customer authentication and conversation history.
- Connect the assistant to order tracking and order-management workflows.
- Add product recommendation and comparison improvements.
- Build a customer-facing chat interface.
- Add automated tests and CI workflows.
- Add observability, structured logging, and production deployment configuration.
- Improve policy ingestion and retrieval evaluation.

## Contributing

Contributions, suggestions, and bug reports are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push the branch: `git push origin feature/your-feature`.
5. Open a Pull Request.

## License

No license file is currently listed in the repository. Unless a license is added, the project should be treated as **all rights reserved**. Add a `LICENSE` file if you want to grant others explicit permission to use, modify, and distribute the code.

---

<p align="center">
  Built with FastAPI, PostgreSQL, Gemini, and MCP.
</p>
