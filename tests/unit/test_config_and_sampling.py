import json
import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError

from sandwich_verification.candidates.importers import import_candidates
from sandwich_verification.candidates.sampling import sample_candidates
from sandwich_verification.config import load_config
from sandwich_verification.evaluation.compare import compare_runs
from sandwich_verification.evaluation.metrics import summarize_reports
from sandwich_verification.evaluation.report import save_run
from sandwich_verification.replay.backend import PoolModelBackend
from sandwich_verification.schemas import load_case
from sandwich_verification.verification.verdict import verify

ROOT = Path(__file__).resolve().parents[2]


class ConfigSamplingTests(unittest.TestCase):
    def test_pilot_overlay_preserves_default_nested_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "configs").mkdir()
            (root / "configs/default.yaml").write_text("rpc:\n  max_transactions: 120\n  timeout_seconds: 15\n", encoding="utf-8")
            (root / "pilot.yaml").write_text("rpc:\n  max_transactions: 30\n", encoding="utf-8")
            cfg = load_config(root, Path("pilot.yaml"))
            self.assertEqual(cfg.rpc.max_transactions, 30)
            self.assertEqual(cfg.rpc.timeout_seconds, 15)

    def test_unknown_duplicate_and_unsafe_yaml_rejected(self):
        for text in ("unknown: true", "backend: pool-model\nbackend: historical-evm",
                     "!!python/object/apply:os.system ['echo unwanted']", "rpc:\n  max_transactions: 0"):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "bad.yaml").write_text(text, encoding="utf-8")
                with self.assertRaises((ValueError, ValidationError)):
                    load_config(root, Path("bad.yaml"))

    def test_stratified_sampling_is_order_independent(self):
        original = load_case(ROOT / "data/manifests/R0.seed.json")
        cases = []
        for i in range(6):
            case = original.model_copy(deep=True)
            case.case_id = f"candidate_{i}"
            case.victim_tx = "0x" + format(i+1, "064x")
            case.sampling_group = "detector_agreement" if i < 3 else "detector_disagreement"
            cases.append(case)
        one = sample_candidates(cases, limit=4, seed=42)
        two = sample_candidates(list(reversed(cases)), limit=4, seed=42)
        self.assertEqual([c.case_id for c in one], [c.case_id for c in two])
        self.assertEqual(sum(c.sampling_group == "detector_agreement" for c in one), 2)

    def test_sampling_rejects_same_victim_under_different_case_ids(self):
        original = load_case(ROOT / "data/manifests/R0.seed.json")
        duplicate = original.model_copy(deep=True)
        duplicate.case_id = "other_id"
        with self.assertRaises(ValueError):
            sample_candidates([original, duplicate], limit=2)

    def test_jsonl_import_keeps_source_and_rejects_incomplete_rows(self):
        original = load_case(ROOT / "data/manifests/R0.seed.json")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.jsonl"
            path.write_text(original.model_dump_json()+"\n", encoding="utf-8")
            self.assertEqual(import_candidates(path)[0].candidate_source, original.candidate_source)
            path.write_text('{"victim_tx":"0x01"}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                import_candidates(path)

    def test_pool_backend_rejects_historical_seed(self):
        seed = load_case(ROOT / "data/manifests/R0.seed.json")
        with self.assertRaises(ValueError):
            PoolModelBackend().replay(seed)

    def test_run_comparison_requires_identical_inputs(self):
        path = ROOT / "tests/fixtures/synthetic/S01_adjacent.json"
        report = verify(load_case(path))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = save_run(root, path, report, 0.1)
            right = save_run(root, path, report, 0.2)
            self.assertTrue(compare_runs(left, right)["identical"])
            other_path = ROOT / "tests/fixtures/synthetic/S02_background_sell.json"
            other = save_run(root, other_path, verify(load_case(other_path)), 0.1)
            with self.assertRaises(ValueError):
                compare_runs(left, other)
            (right / "report.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                compare_runs(left, right)

    def test_summary_retains_denominators_and_failure_reasons(self):
        reports = [verify(load_case(path)) for path in sorted((ROOT / "tests/fixtures/synthetic").glob("S*.json"))]
        summary = summarize_reports(reports)
        self.assertEqual(summary["total_cases"], 13)
        self.assertEqual(summary["original_comparisons"], 11)
        self.assertEqual(summary["original_matches"], 9)
        self.assertEqual(summary["comparable_output_effects"], 6)
        self.assertEqual(summary["reason_counts"]["PROTOCOL_INVALID"], 1)


if __name__ == "__main__":
    unittest.main()
