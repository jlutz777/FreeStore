import datetime
import importlib
import os
import unittest
from unittest.mock import patch

import pytz

from utils import utils


class StoreTimezoneTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(importlib.reload, utils)
        environment = patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)

    def test_store_timezone_is_used_in_both_directions(self):
        os.environ['FREESTORE_TIMEZONE'] = 'America/Los_Angeles'
        importlib.reload(utils)
        for month, expected_hour in ((1, 7), (7, 6)):
            local = datetime.datetime(2020, month, 1, 23, 30)
            utc = datetime.datetime(2020, month, 2, expected_hour, 30)
            self.assertEqual(utils.local_time_to_utc_time(local),
                             utc.strftime(utils.datetime_fmt))
            self.assertEqual(utils.utc_time_to_local_time(utc.strftime(utils.datetime_fmt)),
                             local.strftime(utils.datetime_fmt))

    def test_default_and_missing_dates(self):
        os.environ.pop('FREESTORE_TIMEZONE', None)
        importlib.reload(utils)
        self.assertEqual(utils.utc_time_to_local_time('01/02/2020 03:00'),
                         '01/01/2020 22:00')
        self.assertIsNone(utils.local_time_to_utc_time(None))
        self.assertIsNone(utils.utc_time_to_local_time(None))

    def test_invalid_timezone_is_not_silently_replaced(self):
        os.environ['FREESTORE_TIMEZONE'] = 'Unknown/Store'
        with self.assertRaises(pytz.UnknownTimeZoneError):
            importlib.reload(utils)
