"""Common fixtures for the Easysquare tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture(name="mock_setup_entry")
def mock_async_setup_entry() -> Generator[AsyncMock]:
    """Override async_setup_entry."""
    with patch(
        "custom_components.easysquare.async_setup_entry", return_value=True
    ) as mock_entry:
        yield mock_entry
