#!/usr/bin/env python3
"""Focused unit tests for the Comedian AI PrecedenceLoader and content boundaries."""

import shutil
import tempfile
import unittest
from pathlib import Path

from precedence_loader import PrecedenceLoader


COMIC_DIR = Path(__file__).resolve().parent


class PrecedenceLoaderTests(unittest.TestCase):
    """Verify loader validation, precedence order, and content isolation."""

    def test_live_comic_skill_validates_cleanly(self):
        loader = PrecedenceLoader(COMIC_DIR)
        ok = loader.scan_and_validate()
        self.assertTrue(ok, f"Validation errors: {loader._validation_errors}")
        self.assertEqual(loader._validation_warnings, [])
        self.assertIn("common.joke-craft", loader.shared_skills)
        self.assertEqual(
            sorted(loader.personalities.keys()),
            ["dark", "happy-sunshine", "pragmatic-deadpan"],
        )

    def test_precedence_order_and_allowlist_isolation(self):
        loader = PrecedenceLoader(COMIC_DIR)
        self.assertTrue(loader.scan_and_validate())

        result = loader.compose_prompt(
            model_id="demo-model",
            user_prompt="Write a dry joke about Hungarian train delays.",
            personality_id="pragmatic-deadpan",
            style_hint="observational-dry",
        )
        prompt = result.composed_prompt

        safety_idx = prompt.index("# Platform Safety Constraints")
        product_idx = prompt.index("# Product Constraints")
        user_idx = prompt.index("# User Request")
        persona_idx = prompt.index("# Personality Overlay: pragmatic-deadpan")
        shared_idx = prompt.index("# Shared Skill: common.joke-craft")

        self.assertLess(safety_idx, product_idx)
        self.assertLess(product_idx, user_idx)
        self.assertLess(user_idx, persona_idx)
        self.assertLess(persona_idx, shared_idx)

        self.assertNotIn("AGENTS.md", prompt)
        self.assertNotIn("comedian-ai-implementation-plan", prompt)
        self.assertEqual(result.metadata["personality_id"], "pragmatic-deadpan")

    def test_unknown_personality_raises_clear_error(self):
        loader = PrecedenceLoader(COMIC_DIR)
        self.assertTrue(loader.scan_and_validate())
        with self.assertRaises(ValueError):
            loader.compose_prompt(
                model_id="demo-model",
                user_prompt="Hi",
                personality_id="non-existent-persona",
            )

    def test_deterministic_hash_for_identical_inputs(self):
        loader = PrecedenceLoader(COMIC_DIR)
        self.assertTrue(loader.scan_and_validate())
        r1 = loader.compose_prompt("demo-model", "Prompt", personality_id="dark")
        r2 = loader.compose_prompt("demo-model", "Prompt", personality_id="dark")
        self.assertEqual(r1.metadata["composition_hash"], r2.metadata["composition_hash"])

    def test_rejects_mismatched_personality_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "comic"
            shutil.copytree(COMIC_DIR, tmp_root, ignore=shutil.ignore_patterns("__pycache__"))
            bad_file = tmp_root / "personas" / "dark.md"
            bad_file.write_text(
                bad_file.read_text(encoding="utf-8").replace("id: dark", "id: wrong-id", 1),
                encoding="utf-8",
            )
            loader = PrecedenceLoader(tmp_root)
            self.assertFalse(loader.scan_and_validate())
            self.assertTrue(
                any("does not match filename" in err for err in loader._validation_errors),
                loader._validation_errors,
            )


if __name__ == "__main__":
    unittest.main()
