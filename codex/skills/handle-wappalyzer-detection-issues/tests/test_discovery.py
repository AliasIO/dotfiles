"""Offline regression tests. No credentials, external requests or production state."""

import json
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from discovery import (
    catalog,
    changes,
    github,
    heads,
    history,
    inventory,
    publication,
    screen,
    storage,
)

SHA = "1" * 40
OTHER = "2" * 40
SOURCE = f"https://github.com/a/b/blob/{SHA}/src/technologies/custom.json"
REF = {"id": "id", "repo": "a/b", "sha": SHA, "name": "default", "base": None}
ROW = {
    "name": "Test Product",
    "host": "product.example",
    "file": "src/technologies/custom.json",
    "signals": {"js": ["new"]},
}
RESEARCH = {"names": {}, "hosts": {}}
LEAD = {
    "name": "Test Product",
    "status": "review",
    "track": "ADD",
    "sources": {SOURCE: {"url": SOURCE}},
    "hosts": ["product.example"],
    "fingerprint": "abc",
    "checks": {},
}
REVIEW = {
    "name": "Test Product",
    "fingerprint": "abc",
    "documentation": "https://product.example/docs",
    "examples": ["https://one.example/", "https://two.example/"],
    "control": "https://control.example/",
    "opportunity": "Investigate a specific integration.",
    "observed": "The widget was initialized.",
    "exclude": "Exclude a mere link.",
    "source": SOURCE,
}


def page(nodes, more=False):
    return {
        "nodes": nodes,
        "pageInfo": {"hasNextPage": more, "endCursor": "next"},
        "totalCount": len(nodes),
    }


class Discovery(unittest.TestCase):
    def test_melbourne_weekly_catchup_across_year(self):
        self.assertTrue(inventory.weekly_due(None, date(2026, 12, 22)))
        self.assertFalse(inventory.weekly_due("2026-W52", date(2026, 12, 27)))
        self.assertTrue(inventory.weekly_due("2026-W52", date(2026, 12, 28)))
        self.assertFalse(inventory.weekly_due("2026-W53", date(2027, 1, 1)))
        self.assertTrue(inventory.weekly_due("2026-W53", date(2027, 1, 6)))

    def test_no_private_or_original_repository(self):
        repo = {
            "isPrivate": False,
            "isDisabled": False,
            "databaseId": 123,
            "nameWithOwner": "a/b",
        }
        self.assertTrue(inventory.safe(repo))
        self.assertFalse(inventory.safe({**repo, "isPrivate": True}))
        self.assertFalse(inventory.safe({**repo, "databaseId": github.REPO_ID}))
        self.assertFalse(inventory.safe({**repo, "isDisabled": True}))
        with self.assertRaises(ValueError):
            github.repository('foo/bar"){ viewer {login} }')
        with self.assertRaises(ValueError):
            github.graphql("mutation {bad}")

    def test_nested_renamed_fork_through_inactive_parent(self):
        def repo(name, when, children):
            return {
                "id": name,
                "isPrivate": False,
                "isDisabled": False,
                "databaseId": 123,
                "nameWithOwner": name,
                "isArchived": False,
                "pushedAt": when,
                "forkCount": children,
                "parent": None,
                **dict.fromkeys(f"p{i}" for i in range(len(inventory.LAYOUTS))),
                "p0": {"oid": SHA},
            }

        root = repo("a/b", "2011-01-01", 1)
        middle = repo("c/d", "2020-01-01", 1)
        renamed = repo("e/another", "2026-01-01", 0)

        def batch(names, *args):
            values = {"a/b": root, "e/another": renamed}
            return [(n, values[n]) for n in names]

        with (
            patch.object(inventory, "ROOTS", ["a/b"]),
            patch.object(inventory, "SEARCH", []),
            patch.object(github, "batch", batch),
            patch.object(inventory, "forks", side_effect=[[middle], [renamed]]),
        ):
            found = inventory.discover({})
        self.assertIn("e/another", found["sources"])
        self.assertEqual(found["repositories"], 3)

    def test_detached_branch_and_unavailable_repo_are_different(self):
        with (
            TemporaryDirectory() as temp,
            patch.object(changes, "HOME", Path(temp)),
            patch.object(github.subprocess, "run") as run,
        ):
            proc = run.return_value
            proc.returncode = 1
            proc.stderr = "gh: Not Found (HTTP 404)"
            with self.assertRaises(RuntimeError):
                changes.common("org/repo", SHA, OTHER)
            proc.stderr = "gh: No common ancestor between two revisions. (HTTP 404)"
            self.assertIsNone(changes.common("org/repo", SHA, OTHER))

    def test_branch_pagination_and_pr_only_revision(self):
        head = {"oid": SHA, "committedDate": "2026-12-01T00:00:00Z"}
        repo = {
            "id": "id",
            "databaseId": 100,
            "nameWithOwner": "renamed/repo",
            "isPrivate": False,
            "isDisabled": False,
            "defaultBranchRef": {"name": "main", "target": head},
            "refs": page([{"name": "main", "target": head}], True),
            "pullRequests": page(
                [
                    {
                        "number": 23,
                        "baseRefOid": SHA,
                        "headRefOid": OTHER,
                        "headRepository": {"databaseId": 1, "isPrivate": False},
                    },
                    {
                        "number": 24,
                        "baseRefOid": SHA,
                        "headRefOid": OTHER,
                        "headRepository": {
                            "databaseId": github.REPO_ID,
                            "isPrivate": True,
                        },
                    },
                ]
            ),
        }
        more = page([{"name": "topic", "target": {**head, "oid": OTHER}}])
        with patch.object(
            github,
            "graphql",
            side_effect=[{"nodes": [repo]}, {"repository": {"refs": more}}],
        ):
            refs = list(heads.revisions({"id": {"repo": "old/slug"}}))
        self.assertEqual(
            [x["name"] for x in refs], ["default", "branch/topic", "pull/23"]
        )
        self.assertEqual(refs[2]["repo"], "renamed/repo")
        self.assertEqual(refs[2]["sha"], OTHER)

    def test_incremental_title_index_contains_no_customer_text(self):
        issue = {
            "title": "Technology suggestion: Test Product",
            "updatedAt": "2026-10-01",
            "number": 1,
        }
        pr = {"title": "Add Test-Product", "updatedAt": "2026-10-02", "number": 2}
        for row in (issue, pr):
            row.update(body="", comments=page([]))
        pages = [
            {"repository": {"issues": page([issue])}},
            {"repository": {"pullRequests": page([pr])}},
        ]
        with patch.object(github, "graphql", side_effect=pages + pages):
            first = history.refresh({}, {}, "2026-W52")
            second = history.refresh(first, {}, "2026-W52")
        self.assertEqual(first, second)
        self.assertNotIn("Test", json.dumps(first))
        self.assertEqual(history.index(second)[history.digest("testproduct")], [1, 2])

    def test_name_boundaries_punctuation_and_vendor_domains(self):
        match = history.Mentions(
            {"testproduct": ["vendor.example"], "cplusplustool": [], "ação": []}
        )
        self.assertEqual(
            match.find("Test-Product e AÇÃO"),
            {history.digest("testproduct"), history.digest("ação")},
        )
        self.assertEqual(
            match.find("Loaded cdn.eu.vendor.example/foo and C++ Tool."),
            {history.digest("testproduct"), history.digest("cplusplustool")},
        )
        self.assertFalse(match.find("NotTest-Product or anti-vendor.example"))
        self.assertEqual(
            match.find("a." * 25000 + " vendor.example"),
            {history.digest("testproduct")},
        )

    def test_all_comment_pages_merge_with_titles_without_retaining_text(self):
        issue = {
            "number": 9,
            "updatedAt": "2026-12-01",
            "title": "Add Test Product",
            "body": "Confidential data. Test Product is a widget.",
            "comments": {**page([{"body": "Unrelated note"}], True), "totalCount": 2},
        }
        last = page([{"body": "See sub.vendor.example"}])
        responses = [
            {"repository": {"issues": page([issue])}},
            {"repository": {"issueOrPullRequest": {"comments": last}}},
            {"repository": {"pullRequests": page([])}},
        ]
        topics = {"testproduct": [], "widgetx": ["vendor.example"]}
        with patch.object(github, "graphql", side_effect=responses) as fetch:
            archive = history.refresh({}, topics, "2026-W52")
        self.assertEqual(fetch.call_args_list[1].kwargs["after"], "next")
        self.assertEqual(archive["issues"]["comments"], {"9": 2})
        self.assertEqual(history.index(archive)[history.digest("widgetx")], [9])
        self.assertEqual(history.index(archive)[history.digest("testproduct")], [9])
        for raw in (
            "Confidential",
            "sub.vendor.example",
            "Test Product",
            "Unrelated note",
            "widgetx",
        ):
            self.assertNotIn(raw, json.dumps(archive))
        # An edit removes a mention. Do not accumulate stale matches or mutate the old index.
        updated = dict(issue, updatedAt="2026-12-02", comments=page([]), body="Edited")
        with patch.object(
            github,
            "graphql",
            side_effect=[
                {"repository": {"issues": page([updated])}},
                {"repository": {"pullRequests": page([])}},
            ],
        ):
            changed = history.refresh(archive, topics, "2026-W52")
        self.assertNotIn(history.digest("widgetx"), history.index(changed))
        self.assertEqual(changed["issues"]["comments"], {})
        self.assertEqual(history.index(archive)[history.digest("widgetx")], [9])

    def test_incomplete_discussion_stops_indexing(self):
        row = {"number": 2, "body": "", "comments": {**page([]), "totalCount": 1}}
        with self.assertRaisesRegex(RuntimeError, "Incomplete discussion"):
            history.discussion(row, history.Mentions({}))
        row["comments"] = page([], True)
        with (
            patch.object(
                github,
                "graphql",
                return_value={
                    "repository": {"issueOrPullRequest": {"comments": page([], True)}}
                },
            ),
            self.assertRaisesRegex(RuntimeError, "pagination stalled"),
        ):
            history.discussion(row, history.Mentions({}))

    def test_weekly_backfill_of_old_mentions_for_new_products(self):
        base = {
            "updatedAt": "2026-12-14",
            "number": 10,
            "title": "Changed",
            "body": "",
            "comments": page([]),
        }
        older = dict(base, number=2, updatedAt="2025-11-09", body="New Tool")
        responses = [
            {"repository": {"issues": page([base, older])}},
            {"repository": {"pullRequests": page([])}},
        ]
        topics = {"newtool": []}
        with patch.object(github, "graphql", side_effect=responses * 4):
            first = history.refresh({}, {}, "2026-W51")
            daily = history.refresh(first, topics, "2026-W51")
            self.assertNotIn(history.digest("newtool"), history.index(daily))
            weekly = history.refresh(daily, topics, "2026-W52")
            self.assertEqual(history.index(weekly)[history.digest("newtool")], [2])
            self.assertEqual(weekly, history.refresh(weekly, topics, "2026-W52"))

    def test_same_matches_can_be_screened_again_after_a_ticket_change(self):
        refs = {"a": {**REF, "changes": [ROW, {**ROW, "host": "github.com"}]}}
        candidates = screen.candidates(refs, {})
        self.assertEqual(candidates.topics(), {"testproduct": ["product.example"]})
        archive = {
            "issues": {
                "items": {"4": []},
                "mentions": {"4": [history.digest("testproduct")]},
            }
        }
        related, counts = screen.queue(candidates, RESEARCH, archive, set(), {})
        self.assertEqual(counts, {"source_rows": 2, "related": 1})
        self.assertEqual(related["testproduct"]["checks"]["tickets"], [4])
        fresh, counts = screen.queue(candidates, RESEARCH, {}, set(), {})
        self.assertEqual(counts, {"source_rows": 2, "review": 1})
        self.assertEqual(fresh["testproduct"]["status"], "review")
        self.assertEqual(related["testproduct"]["status"], "related")

    def test_catalog_only_discard_metadata_and_preserve_fix(self):
        a = catalog.products(
            {"One": {"cats": [1], "js": {"Example": ""}, "icon": "old.svg"}}
        )
        b = catalog.products(
            {"One": {"cats": [2], "js": {"Example": ""}, "icon": "new.svg"}}
        )
        self.assertEqual(a, b)
        self.assertNotEqual(history.normalize("C++"), history.normalize("C"))
        self.assertEqual(changes.difference({}, {"js": ["seen"]}, {"js": ["seen"]}), {})
        self.assertEqual(
            changes.difference({"js": ["wide"]}, {}, {}), {"-js": ["wide"]}
        )
        self.assertEqual(screen.fresh({"-js": ["wide"]}, {"js": ["narrow"]}), {})
        self.assertIn("Implicit", catalog.products({"Implicit": {"cats": [1]}}))

    def test_empty_placeholders_do_not_hide_real_js_presence_checks(self):
        p = catalog.products(
            {
                "Thing": {
                    "headers": None,
                    "url": "",
                    "html": [],
                    "meta": {},
                    "js": {"Client": ""},
                }
            }
        )
        self.assertEqual(list(p["Thing"]["fields"]), ["js"])
        self.assertTrue(p["Thing"]["fields"]["js"])

    def test_malformed_file_isolated_from_valid_sibling(self):
        tree = {"src/technologies/a.json": SHA, "src/technologies/b.json": OTHER}
        invalid = json.JSONDecodeError("bad syntax", "broken", 0)
        valid = catalog.products({"Bravo": {"headers": {"x-bravo": ""}}})
        with (
            patch.object(catalog, "tree", return_value=tree),
            patch.object(catalog, "blob", side_effect=[invalid, valid]),
        ):
            rows, quarantine = changes.inspect(REF, ["src/technologies"], {})
        self.assertEqual([r["name"] for r in rows], ["Bravo"])
        self.assertEqual(
            quarantine,
            [{"line": 1, "path": "src/technologies/a.json", "reason": "bad syntax"}],
        )

    def test_unchanged_scan_does_no_network_work(self):
        sources = {"id": {"paths": ["src/technologies"], "parent": None}}
        previous = {
            "id/default": {**REF, "paths": sources["id"]["paths"], "changes": [ROW]}
        }
        with patch.object(catalog, "baseline", side_effect=AssertionError):
            records, stats, errors = changes.scan(sources, [REF], previous)
        self.assertEqual(records, previous)
        self.assertEqual(stats["inspected"], 0)
        self.assertFalse(errors)

    def test_same_commit_once_and_failure_not_acknowledged(self):
        sources = {"id": {"paths": ["src/technologies"], "parent": None}}
        refs = [
            REF,
            {**REF, "name": "branch/alternate"},
            {**REF, "name": "pull/1", "sha": OTHER},
        ]
        with (
            patch.object(catalog, "baseline", return_value={}),
            patch.object(changes, "inspect") as inspect,
        ):
            inspect.side_effect = lambda r, *_: (
                ([ROW], [])
                if r["sha"] == SHA
                else (_ for _ in ()).throw(ValueError("malformed"))
            )
            records, stats, errors = changes.scan(sources, refs, {})
        self.assertEqual(stats["comparisons"], 2)
        self.assertEqual(len(records), 2)
        self.assertIn("id/pull/1", errors)
        self.assertNotIn("id/pull/1", records)

    def test_mirrors_closed_work_and_aliases(self):
        refs = {
            "a": {**REF, "changes": [ROW]},
            "b": {**REF, "repo": "a/c", "name": "pull/5", "changes": [ROW]},
        }
        titles = {"issues": {"items": {"42": history.title_keys("Add Test-Product")}}}
        records, stats = screen.queue(
            screen.candidates(refs, {}), RESEARCH, titles, set(), {}
        )
        self.assertEqual(len(records), 1)
        self.assertEqual(stats["source_rows"], 2)
        lead = records["testproduct"]
        self.assertEqual(len(lead["sources"]), 2)
        self.assertEqual(lead["checks"]["tickets"], [42])
        self.assertEqual(lead["status"], "related")
        same = {"Test Product": {"host": "product.example", "fields": {"js": ["new"]}}}
        self.assertEqual(
            screen.queue(screen.candidates(refs, same), RESEARCH, {}, set(), {})[0], {}
        )
        older = {"Earlier": {"host": "product.example", "fields": {}}}
        data = screen.queue(
            screen.candidates(refs, older), RESEARCH, {}, {"testproduct"}, {}
        )[0]["testproduct"]
        self.assertEqual(data["checks"]["sameHost"], ["Earlier"])
        self.assertTrue(data["checks"]["deleted"])

    def test_prior_hold_and_new_signal_need_reassessment(self):
        refs = {"a": {**REF, "changes": [ROW]}}
        research = {
            "names": {"testproduct": {"name": "Test Product", "decision": "Held"}},
            "hosts": {},
        }
        lead = screen.queue(screen.candidates(refs, {}), research, {}, set(), {})[0][
            "testproduct"
        ]
        self.assertEqual(lead["status"], "related")
        ledger = {
            "testproduct": {
                "state": "held",
                "signals": lead["signals"],
                "reason": "Ambiguous",
            }
        }
        self.assertEqual(
            screen.queue(screen.candidates(refs, {}), research, {}, set(), ledger)[0][
                "testproduct"
            ]["status"],
            "held",
        )
        refs["a"]["changes"] = [{**ROW, "signals": {"meta": ["different"]}}]
        self.assertEqual(
            screen.queue(screen.candidates(refs, {}), research, {}, set(), ledger)[0][
                "testproduct"
            ]["status"],
            "related",
        )

    def test_same_vendor_check_and_new_fix_after_addition(self):
        second = {**ROW, "name": "Test Platform"}
        refs = {"x": {**REF, "changes": [ROW, second]}}
        leads, _ = screen.queue(screen.candidates(refs, {}), RESEARCH, {}, set(), {})
        self.assertEqual(leads["testproduct"]["checks"]["sameHost"], ["Test Platform"])
        original = leads["testproduct"]
        ledger = {
            "testproduct": {
                "state": "filed",
                "url": publication.ISSUE_URL + "32",
                "signals": original["signals"],
                "fingerprint": original["fingerprint"],
            }
        }
        current = {"Test Product": {"host": "product.example", "fields": {}}}
        self.assertEqual(
            screen.queue(screen.candidates(refs, current), RESEARCH, {}, set(), ledger)[
                0
            ]["testproduct"]["status"],
            "filed",
        )
        refs["x"]["changes"] = [{**ROW, "signals": {"headers": ["extra"]}}]
        revived = screen.queue(
            screen.candidates(refs, current), RESEARCH, {}, set(), ledger
        )[0]["testproduct"]
        self.assertEqual(revived["track"], "FIX")
        self.assertEqual(revived["status"], "related")
        self.assertEqual(revived["checks"]["tickets"], [32])
        self.assertNotEqual(screen.issue_key("testproduct", revived), "testproduct")

    def test_splits_large_search_instead_of_truncating_it(self):
        def found(n, rows):
            return {"search": {"repositoryCount": n, **page(rows)}}

        with patch.object(
            github,
            "graphql",
            side_effect=[found(1001, []), found(1, ["a"]), found(1, ["b"])],
        ):
            self.assertEqual(
                list(inventory.search("test", date(2026, 1, 1), date(2026, 1, 2))),
                ["a", "b"],
            )


class Publication(unittest.TestCase):
    def test_evidence_and_novelty(self):
        title, body = publication.draft("testproduct", LEAD, REVIEW, [])
        self.assertEqual(title, "Add detection for Test Product")
        self.assertIn(publication.MARKER, body)
        self.assertNotIn("Submitted by", body)
        for override in (
            {"control": REVIEW["examples"][0]},
            {"examples": ["https://one.example"] * 2},
            {"source": "https://arbitrary.example/"},
            {"opportunity": "@customer"},
            {"fingerprint": "old"},
            {"documentation": "https://github.com/a/b/blob/foo/file.md"},
        ):
            with self.assertRaises(ValueError):
                publication.draft("testproduct", LEAD, {**REVIEW, **override}, [])
        with self.assertRaises(ValueError):
            publication.draft("testproduct", LEAD, REVIEW, [13])
        with self.assertRaises(ValueError):
            publication.draft(
                "testproduct", {**LEAD, "checks": {"deleted": True}}, REVIEW, []
            )

    def test_fix_needs_a_real_incremental_finding(self):
        lead = {**LEAD, "track": "FIX"}
        with self.assertRaises(ValueError):
            publication.draft("testproduct", lead, REVIEW, [])
        title, body = publication.draft(
            "testproduct",
            lead,
            {**REVIEW, "new_evidence": "Replayed an independent miss."},
            [],
        )
        self.assertEqual(title, "Improve detection for Test Product")
        self.assertNotIn("Replayed an independent miss", body)

    def test_live_marker_blocks_duplicate(self):
        with (
            patch.object(publication, "search", return_value={123}),
            self.assertRaises(ValueError),
        ):
            publication.preflight("testproduct", LEAD, [])

    def test_melbourne_count_excludes_customer_form(self):
        command = {"login": "wappalyzer-contributions"}
        row = {
            "author": command,
            "number": 10,
            "createdAt": "2026-12-21T13:05:02Z",
            "body": "<!-- " + publication.MARKER + "a" * 24 + " -->",
        }
        data = page(
            [
                row,
                {**row, "number": 9, "body": "ordinary form"},
                {**row, "number": 8, "createdAt": "2026-12-21T12:59:59Z"},
            ]
        )
        with (
            patch.object(publication, "today", return_value=date(2026, 12, 22)),
            patch.object(
                github, "graphql", return_value={"repository": {"issues": data}}
            ),
        ):
            self.assertEqual(publication.recent(), {10: "a" * 24})

    def test_publication_dry_run_daily_cap_and_timeout(self):
        ledger = {}
        with (
            TemporaryDirectory() as temp,
            patch.object(publication, "HOME", Path(temp)),
            patch.object(publication, "preflight", return_value=[]),
            patch.object(publication, "bot") as bot,
            patch.object(catalog, "published", return_value=(SHA, {})),
            patch.object(publication, "recent") as recent,
        ):

            def submit(apply=True):
                return publication.publish(
                    "testproduct", LEAD, REVIEW, ledger, SHA, apply
                )

            self.assertIn("title", submit(False))
            bot.assert_not_called()
            recent.return_value = {i: str(i) for i in range(5)}
            with self.assertRaisesRegex(RuntimeError, "daily limit"):
                submit()
            self.assertEqual(ledger, {})
            recent.return_value = {}
            bot.side_effect = ["ok", TimeoutError(), "ok"]
            with self.assertRaises(TimeoutError):
                submit()
            self.assertEqual(
                storage.load(Path(temp) / "ledger.json")["testproduct"]["state"],
                "pending",
            )
            with self.assertRaisesRegex(RuntimeError, "prior submission"):
                submit()
            self.assertEqual([x.args[0] for x in bot.call_args_list].count("issue"), 1)

    def test_confirm_interrupted_issue_read_only(self):
        title, body = publication.draft("testproduct", LEAD, REVIEW, [])
        signed = body + "\n\n— Codex"
        saved = {
            "testproduct": {
                "state": "pending",
                "title": title,
                "signed": history.digest(signed),
            }
        }
        issue = {
            "title": title,
            "body": signed,
            "html_url": publication.ISSUE_URL + "25",
            "state": "closed",
            "user": {"login": "wappalyzer-contributions[bot]"},
        }
        with (
            TemporaryDirectory() as temp,
            patch.object(publication, "HOME", Path(temp)),
            patch.object(github, "read") as api,
            patch.object(publication, "bot") as bot,
        ):
            api.return_value = json.dumps({**issue, "body": "changed"})
            with self.assertRaises(ValueError):
                publication.reconcile("testproduct", saved, 25)
            self.assertEqual(saved["testproduct"]["state"], "pending")
            api.return_value = json.dumps(issue)
            publication.reconcile("testproduct", saved, 25)
            self.assertEqual(saved["testproduct"]["state"], "filed")
            bot.assert_not_called()

    def test_master_move_stops_before_issue_post(self):
        with (
            patch.object(publication, "preflight", return_value=[]),
            patch.object(publication, "bot") as bot,
            patch.object(catalog, "published", return_value=(OTHER, {})),
            self.assertRaisesRegex(RuntimeError, "Master changed"),
        ):
            publication.publish("testproduct", LEAD, REVIEW, {}, SHA, True)
        bot.assert_called_once_with("check")


if __name__ == "__main__":
    unittest.main()
