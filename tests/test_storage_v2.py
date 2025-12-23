"""
Storage V2 API tests for HAL-based storage operations

These tests verify:
1. Metadata dump endpoint (all storage modes)
2. HAL-based batch download endpoint
3. Storage info endpoint
4. Batch download estimate endpoint

Run these tests with: pytest tests/test_storage_v2.py -v
"""

import requests
import pytest
import json

LOG_SERVER_URL = "http://localhost:8000"


class TestMetadataDumpEndpoint:
    """Test /api/v2/storage/dump/{run_id} endpoint"""

    def test_dump_endpoint_exists(self):
        """Test 1: Metadata dump endpoint exists and returns 404 for non-existent run"""
        response = requests.get(
            url=f'{LOG_SERVER_URL}/api/v2/storage/dump/99999'
        )
        # Should return 404 (run not found), not 405 (method not allowed)
        assert response.status_code == 404, \
            f"Expected 404 for non-existent run, got {response.status_code}"

    def test_dump_for_existing_run(self):
        """Test 2: Metadata dump works for existing run (any storage mode)"""
        # Try to get dump for run ID 1 (should exist in test environment)
        response = requests.get(
            url=f'{LOG_SERVER_URL}/api/v2/storage/dump/1'
        )
        # Should return 200 (success) or 404 (run not found), not 400 (mode restriction)
        assert response.status_code in [200, 404], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

        if response.status_code == 200:
            # Verify it's a SQLite file
            assert response.headers.get('content-type') == 'application/x-sqlite3', \
                f"Expected SQLite content type, got {response.headers.get('content-type')}"


class TestBatchDownloadV2Endpoint:
    """Test /api/v2/storage/batch-download endpoint"""

    def test_batch_download_endpoint_exists(self):
        """Test 3: HAL batch download endpoint exists"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/v2/storage/batch-download',
            json={"run_ids": [99999]}
        )
        # Should return 404 (no runs found) or 200, not 405 (method not allowed)
        assert response.status_code in [200, 404], \
            f"Unexpected status code: {response.status_code}. Response: {response.text}"

    def test_batch_download_empty_request(self):
        """Test 4: Batch download rejects empty run_ids"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/v2/storage/batch-download',
            json={"run_ids": []}
        )
        # Should return 400 (bad request) or 422 (validation error)
        assert response.status_code in [400, 422], \
            f"Expected 400/422 for empty run_ids, got {response.status_code}"

    def test_batch_download_returns_zip(self):
        """Test 5: Batch download returns ZIP for existing runs"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/v2/storage/batch-download',
            json={"run_ids": [1]}
        )
        if response.status_code == 200:
            # Verify it's a ZIP file
            assert response.headers.get('content-type') == 'application/zip', \
                f"Expected ZIP content type, got {response.headers.get('content-type')}"


class TestBatchDownloadEstimateV2:
    """Test /api/v2/storage/batch-download/estimate endpoint"""

    def test_estimate_endpoint_exists(self):
        """Test 6: Batch download estimate endpoint exists"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/v2/storage/batch-download/estimate',
            json={"run_ids": [1]}
        )
        # Should return 200 or handle gracefully
        assert response.status_code in [200, 404], \
            f"Unexpected status code: {response.status_code}"

    def test_estimate_response_structure(self):
        """Test 7: Estimate response has correct structure"""
        response = requests.post(
            url=f'{LOG_SERVER_URL}/api/v2/storage/batch-download/estimate',
            json={"run_ids": [1, 2, 3]}
        )
        if response.status_code == 200:
            data = response.json()
            # Verify required fields
            assert 'run_count' in data, "Missing run_count field"
            assert 'total_files' in data, "Missing total_files field"
            assert 'estimated_size_mb' in data, "Missing estimated_size_mb field"
            assert 'can_download' in data, "Missing can_download field"
            assert 'runs_detail' in data, "Missing runs_detail field"


class TestStorageInfoV2:
    """Test /api/v2/storage/info/{run_id} endpoint"""

    def test_storage_info_endpoint_exists(self):
        """Test 8: Storage info endpoint exists"""
        response = requests.get(
            url=f'{LOG_SERVER_URL}/api/v2/storage/info/1'
        )
        # Should return 200 or 404
        assert response.status_code in [200, 404], \
            f"Unexpected status code: {response.status_code}"

    def test_storage_info_response_structure(self):
        """Test 9: Storage info response has correct structure"""
        response = requests.get(
            url=f'{LOG_SERVER_URL}/api/v2/storage/info/1'
        )
        if response.status_code == 200:
            data = response.json()
            # Verify required fields
            assert 'mode' in data, "Missing mode field"
            assert 'storage_address' in data, "Missing storage_address field"
            assert 'full_path' in data, "Missing full_path field"


class TestStorageListV2:
    """Test /api/v2/storage/list/{run_id} endpoint"""

    def test_list_endpoint_exists(self):
        """Test 10: Storage list endpoint exists"""
        response = requests.get(
            url=f'{LOG_SERVER_URL}/api/v2/storage/list/1'
        )
        # Should return 200 or 404
        assert response.status_code in [200, 404], \
            f"Unexpected status code: {response.status_code}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
