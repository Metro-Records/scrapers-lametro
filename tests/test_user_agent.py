import scrapelib

from lametro import LametroEventScraper
from lametro.base import USER_AGENT


def test_scrapelib_default_user_agent_is_overridden():
    """
    Canary for a private-API dependency: lametro.base sets
    scrapelib._user_agent, which scrapelib.Scraper.__init__ reads as its
    default. If a scrapelib upgrade stops honoring it, Legistar starts
    returning 403s again.
    """
    assert scrapelib.Scraper().user_agent == USER_AGENT


def test_legistar_internal_scraper_uses_user_agent():
    """
    python-legistar-scraper creates its own web scraper inside our event
    scraper. Make sure nothing in legistar or pupa resets the User-Agent
    after scrapelib sets it.
    """
    scraper = LametroEventScraper(datadir="", jurisdiction="ocd-division/test")

    assert scraper._webscraper.user_agent == USER_AGENT
