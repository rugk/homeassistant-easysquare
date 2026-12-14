"""Test the Easysquare config flow."""

from unittest.mock import AsyncMock, patch

import pytest

from easysquare.client import (
    AuthenticationError,
    EasysquareConfig,
    EasysquareError,
)
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.easysquare.const import DOMAIN

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")

_USER_INPUT = {
    CONF_HOST: "https://portal.example.test/meinelwb/index.html",
    CONF_USERNAME: "tenant",
    CONF_PASSWORD: "test-password",
}


async def test_form(
    hass: HomeAssistant,
    mock_setup_entry: AsyncMock,
) -> None:
    """Test successful validation and entry creation."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}
    assert result["data_schema"](
        {CONF_USERNAME: "", CONF_PASSWORD: ""}
    )[CONF_HOST] == "https://portal1s.easysquare.com/meinelwb/index.html"

    with patch(
        "custom_components.easysquare.config_flow.EasysquareClient"
    ) as client_class:
        client = client_class.return_value
        client.login = AsyncMock()
        client.close = AsyncMock()

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], _USER_INPUT
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Easysquare (portal.example.test)"
    assert result["data"] == _USER_INPUT
    client.login.assert_awaited_once_with("tenant", "test-password")
    client.close.assert_awaited_once()
    assert client_class.call_args.args[0] == EasysquareConfig(
        login_url=_USER_INPUT[CONF_HOST]
    )
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_invalid_auth_recovers(
    hass: HomeAssistant,
    mock_setup_entry: AsyncMock,
) -> None:
    """Test invalid credentials show an error and can be corrected."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with patch(
        "custom_components.easysquare.config_flow.EasysquareClient"
    ) as client_class:
        client = client_class.return_value
        client.login = AsyncMock(side_effect=AuthenticationError("rejected"))
        client.close = AsyncMock()

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], _USER_INPUT
        )
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] == {"base": "invalid_auth"}

        client.login.side_effect = None
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], _USER_INPUT
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_cannot_connect(hass: HomeAssistant) -> None:
    """Test connectivity errors are reported in the form."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with patch(
        "custom_components.easysquare.config_flow.EasysquareClient"
    ) as client_class:
        client = client_class.return_value
        client.login = AsyncMock(side_effect=EasysquareError("offline"))
        client.close = AsyncMock()

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], _USER_INPUT
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}
