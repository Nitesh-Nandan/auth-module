# Auth Module

A production-ready FastAPI authentication and authorization module built with clean architecture principles.

## Features

- **JWT-based authentication** with secure token management
- **Role-based access control** (RBAC) system
- **Clean architecture** with separation of concerns
- **Database migrations** using Alembic
- **Docker support** with PostgreSQL and Redis
- **Comprehensive testing** framework
- **API documentation** with OpenAPI/Swagger

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Migrations**: Alembic
- **Authentication**: JWT tokens
- **Caching**: Redis
- **Containerization**: Docker & Docker Compose
- **Package Manager**: uv

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (if running locally)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/auth-module.git
   cd auth-module
   ```

2. **Set up environment:**
   ```bash
   cp env.template .env
   # Edit .env with your configuration
   ```

3. **Install dependencies:**
   ```bash
   uv sync
   ```

4. **Run with Docker:**
   ```bash
   docker-compose up -d
   ```

5. **Apply database migrations:**
   ```bash
   uv run alembic upgrade head
   ```

6. **Start the application:**
   ```bash
   uv run python main.py
   ```

The API will be available at `http://localhost:8000` with interactive docs at `/api/v1/docs`.

## Project Structure

```
src/
├── api/           # API endpoints and routing
├── core/          # Application configuration and setup
├── models/        # Database models
├── repositories/  # Data access layer
├── schemas/       # Pydantic schemas
├── services/      # Business logic
└── utils/         # Utility functions
```

## API Endpoints

- `POST /api/v1/auth/login` - User authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/refresh` - Token refresh
- `GET /api/v1/auth/me` - Current user info
- `POST /api/v1/auth/logout` - User logout

## Development

### Running Tests
```bash
uv run pytest
```

### Code Formatting
```bash
uv run black src/
uv run isort src/
```

### Database Migrations
```bash
# Create new migration
uv run alembic revision --autogenerate -m "Description"

# Apply migrations
uv run alembic upgrade head

# Rollback migration
uv run alembic downgrade -1
```

## Docker Deployment

### Build and Run
```bash
docker build -t auth-module .
docker run -d -p 8000:8000 --env-file .env --name auth-module-container auth-module
```

### View Logs
```bash
docker logs -f auth-module-container
```

### Azure Container Registry
```bash
az acr login --name <acr-name>
docker tag auth-module <acr-name>.azurecr.io/auth-module:latest
docker push <acr-name>.azurecr.io/auth-module:latest
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | - |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SECRET_KEY` | JWT secret key | - |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiry | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token expiry | `7` |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.
