import pytest
from driver_setup import get_driver


@pytest.fixture
def driver():
    driver = get_driver()
    yield driver
    driver.quit()