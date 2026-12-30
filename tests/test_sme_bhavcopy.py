import unittest
from unittest.mock import Mock, patch

from nselib import capital_market


class TestSmeBhavcopy(unittest.TestCase):
    def test_filename_format_changes_on_13_october_2025(self):
        # NSE/CMTR/70563 changes SME bhavcopy filenames from ddmmyy
        # to ddmmyyyy, effective 13 October 2025.
        dates = (
            ("10-10-2025", "sme101025.csv"),
            ("13-10-2025", "sme13102025.csv"),
            ("13-07-2026", "sme13072026.csv"),
        )
        base_url = "https://nsearchives.nseindia.com/archives/sme/bhavcopy/"

        for endpoint in (capital_market.bhav_copy_sme, capital_market.sme_bhav_copy):
            for trade_date, filename in dates:
                with self.subTest(endpoint=endpoint.__name__, trade_date=trade_date):
                    response = Mock(status_code=200, content=b"SYMBOL, CLOSE PRICE\nABC,100\n")
                    with patch(
                        "nselib.capital_market.capital_market_data.nse_urlfetch",
                        return_value=response,
                    ) as fetch:
                        data = endpoint(trade_date)

                    fetch.assert_called_once_with(base_url + filename)
                    self.assertEqual(list(data.columns), ["SYMBOL", "CLOSEPRICE"])
                    self.assertEqual(data.loc[0, "CLOSEPRICE"], 100)


if __name__ == "__main__":
    unittest.main()
