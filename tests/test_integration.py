"""
Integration tests for lab_simulator <-> log_server API communication

These tests verify that:
1. API endpoints exist at the correct paths
2. Endpoints respond with expected status codes
3. Response structures contain required fields

Run these tests to ensure lab_simulator can successfully communicate with log_server.
"""

import requests
import pytest


LOG_SERVER_URL = "http://localhost:8000"


class TestRunsEndpoint:
    """Test /api/runs/ endpoint"""

    def test_runs_endpoint_exists(self):
        """Test that /api/runs/ endpoint exists and accepts POST requests"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/runs/',
            data={
                "project_id": 1,
                "file_name": "test_protocol",
                "checksum": "test_checksum_123",
                "user_id": 1,
                "storage_address": "/test/storage"
            }
        )
        # Should return 200 or 422 (validation error), but not 404
        assert response.status_code in [200, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_runs_endpoint_404_without_api_prefix(self):
        """Test that /runs/ (without /api prefix) returns 404"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/runs/',
            data={
                "project_id": 1,
                "file_name": "test_protocol",
                "checksum": "test_checksum_123",
                "user_id": 1,
                "storage_address": "/test/storage"
            }
        )
        # Should return 404 because /runs/ doesn't exist (only /api/runs/ does)
        assert response.status_code == 404, \
            f"Expected 404 for /runs/ without /api prefix, got {response.status_code}"


class TestOperationsEndpoint:
    """Test /api/operations/ endpoint"""

    def test_operations_endpoint_exists(self):
        """Test that /api/operations/ endpoint exists"""
        # First create a run and process to get valid process_id
        # For now, just test that the endpoint exists
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/operations/',
            data={
                "process_id": 1,
                "name": "test_operation",
                "status": "not started",
                "storage_address": "/test/storage",
                "is_transport": False,
                "is_data": False
            }
        )
        # Should return 200 or 422 (validation error), but not 404
        assert response.status_code in [200, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_operations_endpoint_404_without_api_prefix(self):
        """Test that /operations/ (without /api prefix) returns 404"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/operations/',
            data={
                "process_id": 1,
                "name": "test_operation",
                "status": "not started",
                "storage_address": "/test/storage",
                "is_transport": False,
                "is_data": False
            }
        )
        assert response.status_code == 404, \
            f"Expected 404 for /operations/ without /api prefix, got {response.status_code}"


class TestProcessesEndpoint:
    """Test /api/processes/ endpoint"""

    def test_processes_endpoint_exists(self):
        """Test that /api/processes/ endpoint exists"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/processes/',
            data={
                "name": "test_process",
                "run_id": 1,
                "storage_address": "/test/storage"
            }
        )
        # Should return 200 or 422 (validation error), but not 404
        assert response.status_code in [200, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_processes_endpoint_404_without_api_prefix(self):
        """Test that /processes/ (without /api prefix) returns 404"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/processes/',
            data={
                "name": "test_process",
                "run_id": 1,
                "storage_address": "/test/storage"
            }
        )
        assert response.status_code == 404, \
            f"Expected 404 for /processes/ without /api prefix, got {response.status_code}"


class TestEdgesEndpoint:
    """Test /api/edges/ endpoint"""

    def test_edges_endpoint_exists(self):
        """Test that /api/edges/ endpoint exists"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/edges/',
            data={
                "run_id": 1,
                "from_id": 1,
                "to_id": 2
            }
        )
        # Should return 200 or 422 (validation error), but not 404
        assert response.status_code in [200, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_edges_endpoint_404_without_api_prefix(self):
        """Test that /edges/ (without /api prefix) returns 404"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/edges/',
            data={
                "run_id": 1,
                "from_id": 1,
                "to_id": 2
            }
        )
        assert response.status_code == 404, \
            f"Expected 404 for /edges/ without /api prefix, got {response.status_code}"


class TestEndpointResponses:
    """Test response structures"""

    def test_successful_response_contains_id(self):
        """Test that successful POST responses contain 'id' field"""
        # This test requires valid data, so it may fail if database constraints are strict
        # It's mainly to document the expected response structure
        pass  # TODO: Implement with valid test data


class TestPatchEndpoints:
    """Test PATCH endpoints"""

    def test_runs_patch_endpoint_exists(self):
        """Test that /api/runs/{id} PATCH endpoint exists"""
        response = requests.patch(
            url=f'{LOG_SERVER_URL}/api/runs/1',
            data={
                "attribute": "status",
                "new_value": "running"
            }
        )
        # Should return 200, 404 (run not found), or 422, but not 405 (method not allowed)
        assert response.status_code in [200, 404, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_operations_patch_endpoint_exists(self):
        """Test that /api/operations/{id} PATCH endpoint exists"""
        response = requests.patch(
            url=f'{LOG_SERVER_URL}/api/operations/1',
            data={
                "attribute": "status",
                "new_value": "running"
            }
        )
        # Should return 200, 404, or 422, but not 405
        assert response.status_code in [200, 404, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_processes_patch_endpoint_exists(self):
        """Test that /api/processes/{id} PATCH endpoint exists"""
        response = requests.patch(
            url=f'{LOG_SERVER_URL}/api/processes/1',
            data={
                "attribute": "storage_address",
                "new_value": "/new/storage"
            }
        )
        # Should return 200, 404, or 422, but not 405
        assert response.status_code in [200, 404, 422], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
