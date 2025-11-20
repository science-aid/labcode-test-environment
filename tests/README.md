# Integration Tests

This directory contains integration tests for the LabCode system, specifically testing the communication between `lab_simulator` and `log_server`.

## Purpose

These tests verify that:
1. API endpoints exist at the correct paths (with `/api` prefix)
2. Endpoints respond with expected status codes
3. lab_simulator can successfully communicate with log_server

## Prerequisites

1. **Docker containers must be running**:
   ```bash
   cd /home/ayumu/Documents/Science-Aid/SciAid-LabCode/labcode-test-environment
   docker compose up -d
   ```

2. **Install pytest** (if not already installed):
   ```bash
   pip install pytest requests
   ```

3. **Verify log_server is accessible**:
   ```bash
   curl http://localhost:8000/docs
   # Should return Swagger UI HTML
   ```

## Running the Tests

### Run all tests
```bash
cd /home/ayumu/Documents/Science-Aid/SciAid-LabCode/labcode-test-environment
python -m pytest tests/test_integration.py -v
```

### Run specific test class
```bash
# Test only runs endpoint
python -m pytest tests/test_integration.py::TestRunsEndpoint -v

# Test only operations endpoint
python -m pytest tests/test_integration.py::TestOperationsEndpoint -v
```

### Run specific test
```bash
python -m pytest tests/test_integration.py::TestRunsEndpoint::test_runs_endpoint_exists -v
```

## Expected Results

All tests should **PASS** if:
- Docker containers are running
- log_server is accessible at `http://localhost:8000`
- All endpoints are registered with `/api` prefix

## Test Structure

### TestRunsEndpoint
- `test_runs_endpoint_exists`: Verifies `/api/runs/` accepts POST requests
- `test_runs_endpoint_404_without_api_prefix`: Verifies `/runs/` (without `/api`) returns 404

### TestOperationsEndpoint
- `test_operations_endpoint_exists`: Verifies `/api/operations/` accepts POST requests
- `test_operations_endpoint_404_without_api_prefix`: Verifies `/operations/` returns 404

### TestProcessesEndpoint
- `test_processes_endpoint_exists`: Verifies `/api/processes/` accepts POST requests
- `test_processes_endpoint_404_without_api_prefix`: Verifies `/processes/` returns 404

### TestEdgesEndpoint
- `test_edges_endpoint_exists`: Verifies `/api/edges/` accepts POST requests
- `test_edges_endpoint_404_without_api_prefix`: Verifies `/edges/` returns 404

### TestPatchEndpoints
- Tests for PATCH endpoints on runs, operations, and processes

## Troubleshooting

### Tests fail with "Connection refused"
- **Cause**: Docker containers are not running
- **Solution**: Run `docker compose up -d`

### Tests fail with 404 for `/api/runs/`
- **Cause**: log_server endpoints are not registered with `/api` prefix
- **Solution**: Check `labcode-log-server/app/main.py` router registration

### Tests fail with 422 (Validation Error)
- **Expected behavior**: This is normal for tests that send incomplete data
- The test passes as long as it's not 404

## Related Documentation

- [debug_v02.md](../playground_impl/history/debug_v02.md): Debugging report for the 404 error issue
- [README.md](../README.md): Main setup instructions for labcode-test-environment
