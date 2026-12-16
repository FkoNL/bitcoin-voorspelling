import copy
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
from scripts import update

UTC = timezone.utc
NOW = datetime(2026, 12, 16, 0, 17, tzinfo=UTC)
ENTRY = {"date": "2026-12-15", "ends_at": "2026-12-16T00:00:00Z",
         "prediction": "up", "start_price": "100", "outcome": None}


class UpdateTests(unittest.TestCase):
    def test_grade(self):
        for pred, end, result, actual in [
            ("up", "101", "correct", "up"),
            ("down", "99", "correct", "down"),
            ("up", "99", "incorrect", "down"),
            ("down", "101", "incorrect", "up"),
            ("up", "100", "flat", "flat"),
        ]:
            with self.subTest(pred=pred, end=end):
                score = update.grade(dict(ENTRY, prediction=pred), end, NOW)
                self.assertEqual(score["result"], result)
                self.assertEqual(score["actual"], actual)
                self.assertAlmostEqual(score["change_pct"], float(end)-100)

    def test_settle_missing_and_immutable(self):
        data = {"forecasts": [copy.deepcopy(ENTRY), dict(ENTRY, date="2026-12-16",
              ends_at="2026-12-17T00:00:00Z"), dict(ENTRY, date="2026-12-14",
              outcome={"result":"incorrect"})]}
        with patch.object(update, "candles", return_value={"2026-12-15": {"close":"98"}}) as fetch:
            update.settle(data, NOW)
            fetch.assert_called_once()
        self.assertEqual(data["forecasts"][0]["outcome"]["result"], "incorrect")
        self.assertIsNone(data["forecasts"][1]["outcome"])
        with patch.object(update, "candles") as fetch:
            update.settle(data, NOW)
            fetch.assert_not_called()

    def test_no_close(self):
        data = {"forecasts": [copy.deepcopy(ENTRY)]}
        with patch.object(update, "candles", return_value={}):
            update.settle(data, NOW)
        self.assertIsNone(data["forecasts"][0]["outcome"])

    def test_parse_with_sources(self):
        raw = "GROEN\nDeze notitie is een voorbeeld. Het is geen feit."
        response = {"status":"completed","output":[
            {"type":"web_search_call","status":"completed"},
            {"type":"message","content":[{"type":"output_text","text":raw,"annotations":[
                {"type":"url_citation","start_index":6,"end_index":36,"url":"https://example.com","title":"Test"}]}]}]}
        result=update.parse_response(response)
        self.assertEqual(result["prediction"], "up")
        self.assertEqual(result["citations"][0]["start"], 0)
        self.assertEqual(result["analysis"], raw[6:])
        response["output"][1]["content"][0]["annotations"]=[]
        with self.assertRaises(RuntimeError): update.parse_response(response)

    def test_invalid_urls(self):
        self.assertFalse(update.safe_url("javascript:alert(1)"))
        self.assertFalse(update.safe_url("https://secret@host.test"))
        self.assertTrue(update.safe_url("https://host.test"))

    def test_no_overwrite_today(self):
        data={"forecasts":[dict(ENTRY,date=NOW.date().isoformat(),ends_at="2026-12-17T00:00:00Z")]}
        with patch.object(update,"load",return_value=data),patch.object(update,"utcnow",return_value=NOW),patch.object(update,"save"),patch.object(update,"ask_ai") as ai:
            update.main()
        ai.assert_not_called()
        self.assertEqual(len(data["forecasts"]),1)

    def test_record_reference_after_ai(self):
        data={"forecasts":[]}
        market={(NOW.date()-update.timedelta(days=i)).isoformat():{"close":"100"} for i in range(1,15)}
        quotes=[{"price":"100","quote_at":update.iso(NOW),"observed_at":update.iso(NOW)},
                {"price":"103","quote_at":update.iso(NOW),"observed_at":update.iso(NOW)}]
        with patch.object(update,"load",return_value=data),patch.object(update,"utcnow",return_value=NOW),patch.object(update,"save"),patch.object(update,"ticker",side_effect=quotes),patch.object(update,"candles",return_value=market),patch.object(update,"ask_ai",return_value={"prediction":"up","analysis":"Test","citations":[]}):
            update.main()
        self.assertEqual(data["forecasts"][0]["start_price"],"103")
        self.assertEqual(data["forecasts"][0]["ends_at"],"2026-12-17T00:00:00Z")

    def test_late_update_skips_ai(self):
        data={"forecasts":[]}
        with patch.dict(update.os.environ,{"ALLOW_LATE_FORECAST":"false"}),patch.object(update,"load",return_value=data),patch.object(update,"utcnow",return_value=NOW.replace(hour=13)),patch.object(update,"save"),patch.object(update,"ask_ai") as ai:
            update.main()
        ai.assert_not_called()
        self.assertEqual(data["status"]["state"],"outside_window")


    def test_explicit_late_update_is_marked(self):
        data={"forecasts":[]}
        late=NOW.replace(hour=13)
        market={(NOW.date()-update.timedelta(days=i)).isoformat():{"close":"100"} for i in range(1,15)}
        quote={"price":"103","quote_at":update.iso(late),"observed_at":update.iso(late)}
        with patch.dict(update.os.environ,{"ALLOW_LATE_FORECAST":"true"}),patch.object(update,"load",return_value=data),patch.object(update,"utcnow",return_value=late),patch.object(update,"save"),patch.object(update,"ticker",return_value=quote),patch.object(update,"candles",return_value=market),patch.object(update,"ask_ai",return_value={"prediction":"up","analysis":"Test","citations":[]}):
            update.main()
        self.assertTrue(data["forecasts"][0]["late_start"])
        self.assertEqual(data["forecasts"][0]["created_at"],update.iso(late))
        self.assertEqual(data["forecasts"][0]["ends_at"],"2026-12-17T00:00:00Z")


if __name__ == "__main__":
    unittest.main()
