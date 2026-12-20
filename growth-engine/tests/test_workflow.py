import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests
import yaml

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "scripts"))

import check_post
import publish
import pull_insights
import review


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.raw = self.root / "insights/raw"
        self.raw.mkdir(parents=True)
        self.folder = self.root / "queue/sample"
        shutil.copytree(BASE / "examples/pocket-ai", self.folder)
        self.manifest = self.folder / "post.yaml"
        self.spec = yaml.safe_load(self.manifest.read_text())

    def update(self, **changes):
        self.spec.update(changes)
        self.manifest.write_text(yaml.safe_dump(self.spec, allow_unicode=True))

    def test_human_gate(self):
        check_post.check(self.folder)
        with patch.object(publish, "request") as api:
            with self.assertRaisesRegex(ValueError, "Yousra"):
                publish.main(self.folder)
            api.assert_not_called()

    def test_missing_media(self):
        (self.folder / "slides/03.jpg").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            check_post.check(self.folder)

    def test_topic_language_and_alt_text(self):
        for field, value in [("mobile_angle", ""), ("ai_concept", ""), ("language_lead", "other"), ("alt_text", [])]:
            with self.subTest(field=field):
                old = self.spec[field]
                self.update(**{field: value})
                with self.assertRaises(ValueError):
                    check_post.check(self.folder)
                self.update(**{field: old})

    def test_app_only(self):
        self.update(approved=True, distribution="collab")
        with self.assertRaisesRegex(ValueError, "app"):
            check_post.check(self.folder, publishing=True)

    def test_uncertain_publish_blocks_retry(self):
        self.update(approved=True)
        def fake(method, path, **kwargs):
            if path.endswith("media_publish"):
                raise requests.Timeout()
            return {"id": "container", "status_code": "FINISHED"}

        with patch.object(publish, "ROOT", self.root), patch.object(publish, "request", side_effect=fake), \
                patch.dict(os.environ, IG_ACCESS_TOKEN="test", IG_USER_ID="1", MEDIA_BASE_URL="https://example.org"):
            with self.assertRaises(requests.Timeout):
                publish.main(self.folder)
            with self.assertRaisesRegex(ValueError, "pending confirmation"):
                publish.main(self.folder)

    def test_scorecard(self):
        (self.raw / "manual.csv").write_text(
            "id,timestamp,captured_at,reach,saved,shares,follows,format,distribution\n"
            "a,2026-01-01T12:00Z,2026-01-07T15:00Z,50,1,2,1,reel,organic\n"
            "a,2026-01-01T12:00Z,2026-01-08T07:00-05:00,100,0,3,,reel,organic\n"
            "b,2026-01-01T12:00Z,2026-01-08T12:00Z,0,0,0,0,reel,organic\n"
            "c,2026-01-01T12:00Z,2026-01-03T12:00Z,200,1,1,1,reel,organic\n")
        rows, notes = review.collect(self.root, review.instant("2026-02-01T00:00Z"))
        self.assertEqual((len(rows), len(notes)), (1, 2))
        self.assertEqual(review.rate(rows[0], "shares"), 30)
        self.assertEqual(review.rate(rows[0], "saved"), 0)
        self.assertIsNone(review.rate(rows[0], "follows"))

    def test_trial_metadata(self):
        self.update(published_id="123", trial_reel=True, distribution="trial", format="reel")
        shutil.move(self.folder, self.root / "published/sample")
        (self.raw / "one.json").write_text(json.dumps([{
            "id": "123", "timestamp": "2026-01-01T00:00Z", "captured_at": "2026-01-08T00:00Z",
            "insights": {"reach": 25, "follows": 2}}]))
        result = review.report(self.root, review.instant("2026-02-01T00:00Z"))
        self.assertIn("trial | reel | AI_EXPLAIN", result)
        self.assertNotIn("median", result)

    def test_partial_metric_error(self):
        def fake(path, metric):
            if "follows" in metric:
                response = requests.Response()
                response.status_code = 400
                raise requests.HTTPError(response=response)
            return {"data": [{"name": "reach", "values": [{"value": 20}]}]}

        with patch.object(pull_insights, "get", side_effect=fake):
            self.assertEqual(pull_insights.metrics("1", ["reach", "follows"]), {"reach": 20})


if __name__ == "__main__":
    unittest.main()
