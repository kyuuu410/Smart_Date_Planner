#!/bin/bash
# Run the backend server
uvicorn backend.main:app --reload --port 8000
