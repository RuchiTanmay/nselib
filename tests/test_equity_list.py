import unittest
from unittest.mock import Mock, patch

from nselib.capital_market import equity_list


class TestEquityList(unittest.TestCase):
    def test_equity_list_includes_isin_without_changing_existing_columns(self):
        existing = ['SYMBOL', 'NAME OF COMPANY', ' SERIES', ' DATE OF LISTING', ' FACE VALUE']
        for header in (' ISIN NUMBER', 'ISIN NUMBER'):
            with self.subTest(header=header):
                csv = (
                    f'SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT,{header}, FACE VALUE\n'
                    'ONE,Example One,EQ,01-APR-2020,10,1,INE000A01001,10\n'
                    'TWO,Example Two,EQ,03-MAY-2021,5,1,INE000B01002,5\n'
                )
                response = Mock(status_code=200, content=csv.encode())
                with patch('nselib.capital_market.capital_market_data.nse_urlfetch', return_value=response):
                    result = equity_list()

                self.assertEqual(list(result.columns), existing + ['ISIN'])
                self.assertEqual(result.set_index('SYMBOL')['ISIN'].to_dict(), {
                    'ONE': 'INE000A01001', 'TWO': 'INE000B01002'
                })

    def test_equity_list_accepts_file_without_isin(self):
        csv = (
            'SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, FACE VALUE\n'
            'ONE,Example One,EQ,01-APR-2020,10\n'
        )
        response = Mock(status_code=200, content=csv.encode())
        with patch('nselib.capital_market.capital_market_data.nse_urlfetch', return_value=response):
            result = equity_list()

        self.assertNotIn('ISIN', result.columns)
        self.assertEqual(result.loc[0, 'SYMBOL'], 'ONE')
