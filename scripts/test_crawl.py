import json
import unittest
from unittest.mock import patch

from scripts import crawl


class CrawlTest(unittest.TestCase):
    def test_nested_split_data(self):
        data = {"pricingApiItems": [{"playgroundName": "A"}]}
        record = "a:" + json.dumps([{"children": [[{"data": data}]]}])
        html = "".join(f"<script>self.__next_f.push([1,{json.dumps(part)}])</script>"
                       for part in (record[:37], record[37:]))
        self.assertEqual(crawl._decode_next_data(html, "pricing"), data)
        self.assertIsNone(crawl._decode_next_data(html, "models"))

    def test_rates(self):
        base = dict(playgroundName="A", componentCode="input-tokens", unitZhCnName="K tokens")
        items = [
            dict(base, coordinateDesc="费用发生时段: 2点～8点", realTimePriceCnyUnit="0.001"),
            dict(base, coordinateDesc="费用发生时段: 0点～2点/8点～24点", realTimePriceCnyUnit="0.002"),
            dict(base, payloadBizText="batch", realTimePriceCnyUnit="0"),
        ]
        prices = crawl.build_price_map({"pricingApiItems": items})["A"]
        self.assertEqual(crawl.first_tier(prices["input-tokens"]), "¥2.0 / M tokens")
        self.assertIn("2点～8点 ¥ 1.0", crawl.build_range_pricing(prices))

    def test_empty_prices_stop_before_write(self):
        with patch.object(crawl, "fetch_data", side_effect=[[{"modelName": "A"}], {"pricingApiItems": []}]),              patch("builtins.open") as output:
            with self.assertRaises(SystemExit):
                crawl.main()
            output.assert_not_called()


if __name__ == "__main__":
    unittest.main()
