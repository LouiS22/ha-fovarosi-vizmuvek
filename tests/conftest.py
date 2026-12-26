import pytest

from custom_components.fovarosi_vizmuvek.const import DETAILS_URL, QUALITY_URL

from .fixture_data import DETAILS_PAGE, quality_page


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    """Egyéni integrációk engedélyezése."""


@pytest.fixture
def site(aioclient_mock):
    aioclient_mock.get(QUALITY_URL, text=quality_page())
    aioclient_mock.get(DETAILS_URL, text=DETAILS_PAGE)
    return aioclient_mock
