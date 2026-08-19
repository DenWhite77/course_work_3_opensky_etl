from unittest.mock import Mock, patch

import pytest

from src.api_client import NominatimClient, OpenSkyClient


@patch("src.api_client.requests.get")
def test_nominatim_client_success(mock_get):
    """Проверяем, что NominatimClient находит координаты."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{"lat": "10.0", "lon": "20.0"}]
    mock_get.return_value = mock_response

    client = NominatimClient()
    coords = client.get_country_coordinates("Testland")
    assert coords == {"lat": 10.0, "lon": 20.0}


@patch("src.api_client.requests.get")
def test_nominatim_client_not_found(mock_get):
    """Проверяем, что NominatimClient возвращает None, если страна не найдена."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = []
    mock_get.return_value = mock_response

    client = NominatimClient()
    coords = client.get_country_coordinates("Nowhereland")
    assert coords is None


@patch("src.api_client.requests.get")
def test_opensky_client_success(mock_get):
    """Проверяем, что OpenSkyClient обрабатывает успешный ответ."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "states": [
            ["abc123", "CALLSIGN", "Country", None, None, 50.0, 60.0, 10000, None, 500]
        ]
    }
    mock_get.return_value = mock_response

    client = OpenSkyClient()
    states = client.get_states()
    assert states is not None
    assert len(states) == 1
    assert states[0][0] == "abc123"


@patch("src.api_client.requests.get")
def test_opensky_client_failure(mock_get):
    """Проверяем, что OpenSkyClient обрабатывает ошибку и возвращает None."""
    mock_get.side_effect = Exception("Network error")

    client = OpenSkyClient()
    states = client.get_states()
    assert states is None
