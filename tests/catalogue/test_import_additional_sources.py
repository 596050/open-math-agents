"""Boundary checks for status, rights, and reward treatment in new imports."""
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("additional_import", ROOT / "scripts/catalogue/import_additional_sources.py")
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


class AdditionalSourceBoundaries(unittest.TestCase):
    def test_dated_automata_posts_are_not_current_open_certificates(self):
        rows = IMPORTER.records_for(IMPORTER.read_snapshot("automata-exchange"))
        self.assertEqual(len(rows), 102)
        self.assertEqual({row["researchStatus"] for row in rows}, {"unknown"})
        agendas = [row for row in rows if row["recordType"] == "research-agenda"]
        self.assertEqual({row["sourceId"] for row in agendas}, {"20.06", "22.13"})
        self.assertTrue(all(row["sourceMetadata"]["formalization"]["readiness"] == "statement-required" for row in agendas))

    def test_kimberling_keeps_solved_status_and_donations_out_of_cash_prizes(self):
        rows = IMPORTER.records_for(IMPORTER.read_snapshot("kimberling"))
        self.assertEqual(len(rows), 24)
        self.assertEqual(sum(row["researchStatus"] == "solved" for row in rows), 14)
        self.assertEqual(sum(row["researchStatus"] == "open" for row in rows), 10)
        for row in rows:
            reward = row["sourceMetadata"]["reward"]
            self.assertFalse(reward["paymentToSolver"])
            self.assertTrue(reward["notActiveSolverCashPrize"])
            self.assertFalse(row["sourceMetadata"].get("prizeIds"))
        by_id = {row["sourceId"]: row for row in rows}
        self.assertEqual(by_id["16"]["researchStatus"], "solved")
        self.assertEqual(by_id["24"]["researchStatus"], "solved")
        self.assertEqual(by_id["12"]["sourceMetadata"]["formalization"]["readiness"], "statement-required")

    def test_no_unsupported_source_text_or_compilation_claims(self):
        for key in IMPORTER.SNAPSHOT_HASHES:
            for row in IMPORTER.records_for(IMPORTER.read_snapshot(key)):
                self.assertEqual(row["statement"], "")
                self.assertEqual(row["rights"]["mode"], "metadata-only")
                self.assertFalse(row["sourceMetadata"]["formalization"]["compiled"])
                self.assertFalse(row["sourceMetadata"]["currentResearchStatusIndependentlyChecked"])


if __name__ == "__main__":
    unittest.main()
