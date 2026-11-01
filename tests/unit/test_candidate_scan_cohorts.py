import unittest

from scripts.screen_public_rpc_candidates import sampling_cohort_for
from sandwich_verification.schemas import SeedCase, load_case


class CandidateScanCohortTests(unittest.TestCase):
    def test_pre_london_and_post_london_are_distinct_at_fork_boundary(self):
        self.assertEqual(sampling_cohort_for(10_000_835, 12_965_000), "pre_london_exploratory")
        self.assertEqual(sampling_cohort_for(12_965_000, 15_537_394), "post_london")

    def test_scan_cannot_cross_london_boundary(self):
        with self.assertRaisesRegex(ValueError, "separate sampling cohorts"):
            sampling_cohort_for(12_964_999, 12_965_001)

    def test_scan_must_stay_inside_supported_v2_pre_merge_range(self):
        with self.assertRaises(ValueError):
            sampling_cohort_for(10_000_834, 10_000_900)
        with self.assertRaises(ValueError):
            sampling_cohort_for(15_537_393, 15_537_395)

    def test_seed_case_schema_accepts_pre_london_sampling_group(self):
        source = load_case("data/manifests/R0.seed.json")
        data = source.model_dump()
        data["sampling_group"] = "pre_london_exploratory"
        case = SeedCase.model_validate(data)
        self.assertEqual(case.sampling_group, "pre_london_exploratory")


if __name__ == "__main__":
    unittest.main()
