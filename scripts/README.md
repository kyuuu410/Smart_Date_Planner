# Scripts

Utility scripts for the Smart Date Planner project.

## Available Scripts

### `setup.sh`
Initial project setup script. Installs dependencies for both frontend and backend.

```bash
bash scripts/setup.sh
```

### `run_backend.sh`
Starts the FastAPI backend server.

```bash
bash scripts/run_backend.sh
```

Then access the API at `http://localhost:8000`

### `list_models.js` / `list_models.py`
Lists available AI models from various providers.

```bash
# JavaScript version
node scripts/list_models.js

# Python version
python scripts/list_models.py
```

## Running the Application

1. **Start Backend:**
   ```bash
   bash scripts/run_backend.sh
   ```

2. **Start Frontend (in another terminal):**
   ```bash
   npm run dev
   ```

3. **Access the app:**
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:8000`
   - API Docs: `http://localhost:8000/docs`
