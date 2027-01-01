import hashlib
import json
import unittest

import update


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.source = update.FORMULA.read_text(encoding="utf-8")
        self.current = update.formula_tag(self.source)
        self.tag = f"v{update.version(self.current)[0] + 1}.0.0"
        self.assets = []
        lines = []
        for platform, char in zip(update.PLATFORMS, "ab"):
            name = f"harpoon-{self.tag}-{platform}.tar.gz"
            lines.append(f"{char * 64}  {name}\n")
            self.assets.append({"name": name, "state": "uploaded", "digest": "sha256:" + char * 64})
        self.manifest = "".join(lines).encode()
        self.assets.append({"name": "SHA256SUMS.txt", "state": "uploaded",
                            "digest": "sha256:" + hashlib.sha256(self.manifest).hexdigest()})
        self.release = {"tag_name": self.tag, "prerelease": False, "draft": False, "assets": self.assets}

    def apply(self):
        return update.candidate(self.source, self.release, lambda _: self.manifest)

    def test_published_tag_and_manual_fallback(self):
        urls = []

        def download(url):
            urls.append(url)
            return json.dumps(self.release)

        self.assertEqual(update.get_release(self.tag, download), self.release)
        self.assertEqual(update.get_release("", download), self.release)
        base = "https://api.github.com/repos/jackdimarco/harpoon/releases"
        self.assertEqual(urls, [f"{base}/tags/{self.tag}", f"{base}/latest"])
        with self.assertRaisesRegex(ValueError, "does not match"):
            update.get_release(self.current, download)
        for tag in ("v1.0.1-beta", "../latest"):
            with self.assertRaisesRegex(ValueError, "Invalid stable"):
                update.get_release(tag, self.fail)

    def test_update_and_repeat(self):
        result = self.apply()
        self.assertNotIn(self.current, result)
        for platform, char in zip(update.PLATFORMS, "ab"):
            self.assertIn(f'/{self.tag}/harpoon-{self.tag}-{platform}.tar.gz"\n    sha256 "{char * 64}"', result)
        self.source = result
        self.assertEqual(self.apply(), result)
        self.source = result.replace("a" * 64, "c" * 64)
        with self.assertRaisesRegex(ValueError, "without a version bump"):
            self.apply()

    def test_stable_releases_only(self):
        for tag in ("v0.0.0", "v2.0.0-rc1", "v1.0.0\nother", "test"):
            self.release["tag_name"] = tag
            with self.assertRaises(ValueError):
                self.apply()
        self.release["tag_name"] = self.tag
        for flag in ("prerelease", "draft"):
            self.release[flag] = True
            with self.assertRaises(ValueError):
                self.apply()
            self.release[flag] = False

    def test_manifest_and_both_archives_required(self):
        with self.assertRaisesRegex(ValueError, "manifest digest mismatch"):
            update.candidate(self.source, self.release, lambda _: b"corrupt")
        self.assets[0]["digest"] = "sha256:" + "c" * 64
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self.apply()
        self.assets.pop(0)
        with self.assertRaises(ValueError):
            self.apply()
