"""Local brand regression tests. No real posts, uploads or live API calls."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import brand
import check_post
import diagrams
import render_carousel as renderer


class BrandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "draft"
        shutil.copytree(ROOT / "examples/pocket-ai", self.folder)
        self.manifest = self.folder / "post.yaml"
        self.spec = yaml.safe_load(self.manifest.read_text())

    def update(self, **changes):
        self.spec.update(changes)
        self.manifest.write_text(yaml.safe_dump(self.spec))

    def record(self, source, names):
        (self.folder / "slides.json").write_text(json.dumps(source))
        record = brand.receipt(self.folder, self.folder, names)
        (self.folder / brand.RECEIPT).write_text(json.dumps(record))

    def test_kit_is_portable_and_detects_drift(self):
        live = brand.fingerprint()
        with patch.object(brand, "SOURCE", self.folder / "no-external-kit"):
            self.assertEqual(brand.fingerprint(), live)
        source = self.folder / "kit"
        shutil.copytree(brand.KIT, source)
        (source / brand.TOKENS).write_text("{}")
        with patch.object(brand, "SOURCE", source):
            with self.assertRaisesRegex(ValueError, "Kit changed"):
                brand.fingerprint()

    def test_typography_logo_and_colors(self):
        self.assertEqual(brand.colors["rose"], "#FFA9CC")
        self.assertEqual(brand.colors["mint"], "#A1F8CE")
        self.assertIn(brand.colors["rose"], diagrams.phone())
        for kind, diagram, theme, mode in [
                ("hook", "phone", "mint", "light"), ("cover", "phone", "mint", "light"),
                ("point", "compare", "rose", "light"), ("point", "bits", "night", "dark"),
                ("cta", "chat", "night", "dark"), ("post", "", "rose", "light")]:
            slide = {"kind": kind, "headline": "A test", "diagram": diagram}
            markup = renderer.slide_html(slide, 1, 1, {}, self.folder, "4:5")
            self.assertIn(f'class="{kind} {theme}"', markup)
            self.assertIn(brand.data_uri(brand.LOGOS[mode], "image/svg+xml"), markup)
            self.assertIn('font-family:"DM Sans"', markup)
            self.assertIn('font-family:"IBM Plex Mono"', markup)
            self.assertIn("data:font/ttf;base64,", markup)
            self.assertNotIn("fonts.googleapis.com", markup)
            self.assertNotIn("01 / 01", markup)

    def test_off_brand_styles_fail(self):
        for invalid in [{"theme": "blue"}, {"font": "Lato"}, {"background": "#fff"},
                        {"diagram": "chat", "theme": "paper"}, {"logo": "other.svg"}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                renderer.theme_for(invalid, "point")
        with self.assertRaises(ValueError):
            renderer.theme_for({"theme": "rose"}, "cover")

    def test_preserve_approved_files(self):
        self.update(approved=True)
        with self.assertRaisesRegex(ValueError, "Preserve"):
            renderer.main(self.folder)

    def test_changed_or_missing_receipt(self):
        path = self.folder / brand.RECEIPT
        record = json.loads(path.read_text())
        record["kit"] = "older palette"
        path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "Brand kit"):
            check_post.check(self.folder)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing brand render"):
            check_post.check(self.folder)

    def test_carousel_order_and_replacement(self):
        original = self.spec["media"]
        self.update(media=original[::-1])
        with self.assertRaisesRegex(ValueError, "render order"):
            check_post.check(self.folder)
        self.update(media=original)
        shutil.copyfile(self.folder / original[1], self.folder / original[0])
        with self.assertRaisesRegex(ValueError, "changed brand asset"):
            check_post.check(self.folder)

    def test_copy_changes_require_new_render(self):
        (self.folder / "slides.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "slides.json changed"):
            check_post.check(self.folder)

    def test_standalone_post(self):
        shutil.copyfile(self.folder / "slides/01.jpg", self.folder / "post.jpg")
        self.record({"post": {"headline": "One post"}}, ["post.jpg"])
        self.update(format="post", media=["post.jpg"], alt_text=["One photo"])
        check_post.check(self.folder)
        self.update(approved=True)
        with self.assertRaisesRegex(ValueError, "Use the app"):
            check_post.check(self.folder, publishing=True)

    def test_reel_needs_reviewed_export_cover_and_overlay(self):
        video = self.folder / "reel.mp4"
        video.write_bytes(b"unit test bytes")
        overlay = self.folder / "overlays/01.png"
        overlay.parent.mkdir(exist_ok=True)
        overlay.write_bytes(b"overlay test bytes")
        self.record({"cover": {"headline": "One test"}, "overlays": [{"body": "One caption"}]},
                    ["cover.jpg", "overlays/01.png"])
        self.update(format="reel", media=[video.name], alt_text=["Video"])
        with self.assertRaisesRegex(ValueError, "Inspect the final Reel"):
            check_post.check(self.folder)
        self.update(reviewed_reel_sha256=brand.file_hash(video))
        check_post.check(self.folder)
        video.write_bytes(b"replacement")
        with self.assertRaisesRegex(ValueError, "Inspect the final Reel"):
            check_post.check(self.folder)
        overlay.unlink()
        with self.assertRaisesRegex(ValueError, "overlays/01.png"):
            check_post.check(self.folder)
        (self.folder / "cover.jpg").unlink()
        with self.assertRaisesRegex(ValueError, "cover.jpg"):
            check_post.check(self.folder)


if __name__ == "__main__":
    unittest.main()
