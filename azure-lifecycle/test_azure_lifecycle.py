"""Run from the repo root: python3 -m unittest discover azure-lifecycle

Titles and dates here are real notices from Microsoft's Azure Updates feed.
"""
import copy
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import catalog
import check_updates as cu
import new_services as ns

TODAY = date(2026, 12, 23)


def notice(title, month, description="", tags=("Retirements",), ident="1", created="2026-12-20T00:00:00Z"):
    year, name = month.split("-")
    return {"id": ident, "title": title, "description": description, "tags": list(tags), "created": created,
            "modified": created, "availabilities": [{"ring": "Retirement", "year": int(year), "month": name}]}


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.saved = cu.CATALOG
        cu.CATALOG = copy.deepcopy(cu.CATALOG)

    def tearDown(self):
        cu.CATALOG = self.saved

    def service(self, name, status="GA", eol=None):
        s = cu.CATALOG[cu.key(name)]
        s["status"], s["eolDate"] = status, eol
        return s

    def test_whole_service_is_updated(self):
        for name, title, month, text, day in (
            ("Azure Data Share", "Retirement: Azure Data Share will be retired on November 12, 2029 ", "2029-November", "", "2029-11-12"),
            ("Azure Fluid Relay", "Retirement: Azure Fluid Relay", "2027-June", "<p>On June 2, 2027, we will retire Azure Fluid Relay.</p>", "2027-06-02"),
            ("Azure Dedicated HSM", "Retirement: Azure Dedicated HSM", "2028-July", "Support for existing customers until July 31, 2028.", "2028-07-31"),
            ("Azure Cache for Redis", "Retirement: Azure Cache for Redis is retiring on September 30, 2028.", "2028-September", "", "2028-09-30"),
            ("Azure Cosmos DB for PostgreSQL", "Retirement: Azure Cosmos DB for PostgreSQL will retire on March 31, 2029", "2029-March", "", "2029-03-31"),
        ):
            with self.subTest(name):
                self.service(name)
                updates, changes, to_read = cu.review([notice(title, month, text)], TODAY)
                self.assertEqual((updates[name]["status"], updates[name]["eolDate"]), ("Deprecated", day))
                self.assertEqual((len(changes), to_read), (1, []))

    def test_partial_retirements_change_nothing(self):
        for title, month in (
            ("Retirement: Azure AI Content Safety selected features will be retired on April 30, 2027", "2027-April"),
            ("Retirement: Azure CDN will be retired on December 1 2025 in China", "2025-December"),
            ("Retirement: Azure Managed Grafana Essential SKU will retire on March 30, 2027", "2027-March"),
            ("Retirement: Azure Kubernetes Service support for Ubuntu 22.04 ", "2027-June"),
            ("Retirement: Azure Databricks Standard tier will retire by October 2026", "2026-October"),
            ("Retirement: Azure Cosmos DB for PostgreSQL will retire on March 31, 2029 in Azure Government", "2029-March"),
            ("Retirement: Support for Node 22 LTS ends on April 30, 2027", "2027-April"),
            ("Retirement: Microsoft Defender for Cloud Deprecation in Microsoft Azure Operated by 21Vianet Announcement", "2026-August"),
            ("Retirement: Azure Cache for Redis Enterprise is retiring on March 30, 2027 and new creation requests will be blocked starting April 1, 2026", "2027-March"),
        ):
            with self.subTest(title):
                updates, changes, to_read = cu.review([notice(title, month)], TODAY)
                self.assertEqual((updates, changes, len(to_read)), ({}, [], 1))

    def test_no_exact_date_changes_nothing(self):
        self.service("Azure Fluid Relay")
        for text in ("Retires in June 2027.", "Ends May 2, 2027.", "Ends June 2, 2027. Read-only from June 1, 2027."):
            with self.subTest(text):
                updates, _, to_read = cu.review([notice("Retirement: Azure Fluid Relay", "2027-June", text)], TODAY)
                self.assertEqual((updates, len(to_read)), ({}, 1))

    def test_known_date_is_quiet(self):
        self.service("Azure Data Share", "Deprecated", "2029-11-12")
        item = notice("Retirement: Azure Data Share will be retired on November 12, 2029", "2029-November")
        self.assertEqual(cu.review([item], TODAY), ({}, [], []))

    def test_latest_notice_wins(self):
        self.service("Azure Data Share")
        old = notice("Retirement: Azure Data Share will be retired on May 1, 2029", "2029-May", created="2026-11-01T00:00:00Z")
        new = notice("Retirement: Azure Data Share will be retired on November 12, 2029", "2029-November")
        updates, changes, _ = cu.review([new, old], TODAY)
        self.assertEqual((updates["Azure Data Share"]["eolDate"], len(changes)), ("2029-11-12", 1))

    def test_preview_becomes_generally_available(self):
        self.service("Azure Agent Grid", "Preview")
        item = {**notice("Generally Available: Azure Agent Grid", "2027-June", tags=("Features",)), "availabilities": []}
        self.assertEqual(cu.review([item], TODAY)[0]["Azure Agent Grid"]["status"], "GA")

    def test_new_services_are_suggested_but_features_are_not(self):
        def kinds(title):
            return [i["kind"] for i in cu.review([{**notice(title, "2027-June", tags=("Features",)), "availabilities": []}], TODAY)[2]]
        self.assertEqual(kinds("Generally Available: Azure Imaginary Weather Station"), ["new"])      # invented, so it never joins the list
        for title in ("Generally Available: Azure Cosmos DB Shell", "Generally Available: Terraform support for Azure HorizonDB ",
                      "Generally Available: Azure HorizonDB now available in 15 regions", "Generally Available: Azure SQL updates for June"):
            self.assertEqual(kinds(title), [], title)

    def test_feed_text_cannot_mention_or_link(self):
        text = cu.report([], [{"title": "Hi @ws360 [x](http://evil.example)", "link": "https://azure.microsoft.com/updates?id=1", "kind": "new"}])
        self.assertNotIn("@ws360", text)
        self.assertNotIn("[x](", text)


class NewServiceTests(unittest.TestCase):
    """Three real notices, with Microsoft's wording shortened."""

    def draft(self, title, text, categories=(), products=(), created="2026-11-17T16:00:00Z"):
        item = {"id": "580748", "title": title, "description": text, "tags": ["Features"], "productCategories": list(categories),
                "products": list(products), "created": created, "modified": created, "availabilities": []}
        found = [i for i in cu.review([item], TODAY)[2] if i["kind"] == "new"]
        return found[0]["draft"] if found else None

    def setUp(self):
        self.saved = cu.CATALOG, cu.KNOWN
        cu.CATALOG = {k: v for k, v in cu.CATALOG.items() if k not in ("infrastructure resiliency manager", "multicloud interconnect")}
        cu.KNOWN = cu.KNOWN - {"infrastructure resiliency manager", "multicloud interconnect"}

    def tearDown(self):
        cu.CATALOG, cu.KNOWN = self.saved

    def test_generally_available(self):
        d = self.draft("Generally Available: Azure Infrastructure Resiliency Manager",
                       "<p>Azure Infrastructure Resiliency Manager is now generally available, offering a unified experience to strengthen resiliency across Azure. More.</p>")
        self.assertEqual(d["entry"], {
            "name": "Azure Infrastructure Resiliency Manager", "category": "Management", "status": "GA", "gaDate": "2026-11-17",
            "description": "Offering a unified experience to strengthen resiliency across Azure.",
            "sourceUrl": "https://azure.microsoft.com/updates?id=580748", "checkedOn": "2026-12-23"})
        self.assertFalse(d["categoryFound"])

    def test_preview(self):
        d = self.draft("Public Preview: Azure Multicloud Interconnect",
                       "Announcing the public preview of Azure Multicloud Interconnect, a managed service that provides private connectivity between clouds.",
                       ["Hybrid + multicloud", "Networking"], ["Azure ExpressRoute"])
        self.assertEqual((d["entry"]["status"], d["entry"]["previewDate"], d["entry"]["category"]), ("Preview", "2026-11-17", "Networking"))
        self.assertEqual(d["entry"]["description"], "A managed service that provides private connectivity between clouds.")
        self.assertIn("Azure ExpressRoute", ns.body(d, cu.safe))

    def test_versions_are_not_services(self):
        for title in ("Generally Available: Azure Linux 4.0", "Public Preview: Azure Payments HSM v2", "Generally Available: Azure MCP Server 3.0"):
            self.assertIsNone(self.draft(title, "Text."), title)

    def test_description_starts_cleanly(self):
        self.assertEqual(cu.summary("Azure Compute Spot plus, now in public preview, is an enhanced tier of Azure Spot Virtual Machines.", "Azure Compute Spot plus"),
                         "An enhanced tier of Azure Spot Virtual Machines.")

    def test_long_text_is_cut_at_a_word(self):
        text = cu.summary("Azure Thing helps teams " + "do many useful things " * 20, "Azure Thing")
        self.assertTrue(len(text) <= 201 and text.endswith("…"), text)

    def test_entry_goes_in_its_alphabetical_place(self):
        d = self.draft("Generally Available: Azure Infrastructure Resiliency Manager", "It helps you plan for outages across Azure regions.")
        services = ns.insert(catalog.read(catalog.SERVICES_FILE), d["entry"])
        order = [(s["category"].lower(), s["name"].lower()) for s in services]
        self.assertEqual(order, sorted(order))


class TypedDateTests(unittest.TestCase):
    def test_everyday_formats(self):
        for text in ("2026-11-01", "2026-11-1", " 2026-11-01 ", "`2026-11-01`", "2026/11/1", "11/1/2026", "11-01-2026", "Nov 1, 2026", "November 1 2026"):
            self.assertEqual(cu.typed_date(text), date(2026, 11, 1), text)

    def test_nonsense_is_refused(self):
        for text in ("last month", "2026-13-01", "2026-02-30", "11/26", "2099-01-01"):
            with self.assertRaises(cu.argparse.ArgumentTypeError, msg=text):
                cu.typed_date(text)


class CatalogTests(unittest.TestCase):
    def test_services_file_is_sound(self):
        self.assertEqual(catalog.problems(catalog.read(catalog.SERVICES_FILE)), [])

    def test_page_holds_the_current_data(self):
        block = catalog.BLOCK.search(catalog.PAGE.read_text(encoding="utf-8"))[0]
        expected = catalog.page_data(catalog.read(catalog.SERVICES_FILE), catalog.read(catalog.STATE_FILE))
        self.assertIn(expected, block, "Run: python3 azure-lifecycle/catalog.py")

    def test_mistakes_are_caught(self):
        bad = {"name": "X", "category": "Compute", "description": "d", "status": "Gone", "eolDate": "30/09/2028"}
        self.assertEqual(len(catalog.problems([bad, bad])), 5)

    def test_data_cannot_close_the_script_block(self):
        self.assertNotIn("</script>", catalog.page_data([{"name": "</script>"}], {"lastChecked": "2026-12-23"}))


if __name__ == "__main__":
    unittest.main()
