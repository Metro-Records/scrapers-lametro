from dateutil import parser
import logging
import os
import pytz

from legistar.events import LegistarAPIEventScraper, WebCalendarFallbackMixin
import scrapelib
from scrapelib import Scraper

try:
    from .secrets import TOKEN
except ImportError:
    TOKEN = os.getenv("LEGISTAR_API_TOKEN", "")


LOGGER = logging.getLogger(__name__)

# Legistar's CDN returns 403 Forbidden for scrapelib's default
# User-Agent ("scrapelib x.y python-requests/x.y"), for both the web interface
# (metro.legistar.com) and the API (webapi.legistar.com). Send a browser
# User-Agent instead.
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# scrapelib.Scraper.__init__ reads this module-level default, so overriding it
# here covers every scraper: ours, and the ones python-legistar-scraper creates
# internally. It's a private name; tests/test_user_agent.py will fail if a
# scrapelib upgrade stops honoring it.
scrapelib._user_agent = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


class LAMetroAPIWebEventScraper(
    WebCalendarFallbackMixin, LegistarAPIEventScraper, Scraper
):
    BASE_URL = "https://webapi.legistar.com/v1/metro"
    WEB_URL = "https://metro.legistar.com/"
    EVENTSPAGE = "https://metro.legistar.com/Calendar.aspx"
    TIMEZONE = "America/Los_Angeles"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if TOKEN:
            self.params = {"token": TOKEN}

    def _detail_page_not_available(self, api_event):
        return api_event["EventAgendaStatusName"] == "Draft"

    def _not_in_web_interface(self, api_event):
        return api_event["EventBodyName"] == "OCEO Draft Review"

    def _event_key(self, event):
        """
        The base scraper parses the event time from the related calendar
        event, but issues a request to every single one, which takes a
        really long time. Parse the date and time from the event instead.
        """
        event_time = pytz.timezone(self.TIMEZONE).localize(
            parser.parse(f"{event['Meeting Date']} {event['Meeting Time']}", fuzzy=True)
        )

        key = (event["Name"]["label"], event_time)

        return key
