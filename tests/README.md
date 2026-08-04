# Tests

This directory contains all test files for the Smart Date Planner project.

## Frontend Tests

Located in `frontend/`:

- **`test_map.html`** - Standalone Kakao Maps API test
- **`test_kakao_map.html`** - Alternative Kakao Maps test

### Running Frontend Tests

Open the HTML files directly in a browser:
```bash
# From project root
open tests/frontend/test_map.html
```

## Backend Tests

Located in `backend/`:

- **`test_backend.py`** - Backend API tests
- **`debug_verification.py`** - Debug utilities for verification

### Running Backend Tests

```bash
# From project root
python tests/backend/test_backend.py
```

## Future Tests

- Unit tests for React components
- Integration tests for API endpoints
- E2E tests for user flows
