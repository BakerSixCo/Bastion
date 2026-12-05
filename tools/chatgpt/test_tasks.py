"""Tests for tools/chatgpt/tasks.py: python -I tools/chatgpt/test_tasks.py"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tasks  # noqa: E402


def task(id_, lane="A", status="ready", order="1", branch=None, updated="2026-12-05 07:00", needs="", body=None):
    head = ["---", f"id: {id_}", f"lane: {lane}", f"status: {status}"]
    if order:
        head.append(f"order: {order}")
    head += [f"branch: {branch or 'chatgpt/' + id_}", f"updated: {updated}"]
    if needs:
        head.append(f"needs: {needs}")
    return f"{id_}.md", "\n".join(head + ["---", "", body or f"# {id_}: a task", "", "Spec."]) + "\n"


class ParseTest(unittest.TestCase):
    def test_front_matter_and_body(self):
        meta, body = tasks.parse(task("x-1", status="fix  # sent back")[1])
        self.assertEqual(meta["status"], "fix")
        self.assertEqual(tasks.title(body), "x-1: a task")

    def test_crlf(self):
        meta, _ = tasks.parse(task("x-1")[1].replace("\n", "\r\n"))
        self.assertEqual(meta["lane"], "A")


class ValidateTest(unittest.TestCase):
    def problems(self, *files):
        return tasks.tasks_from(list(files))[1]

    def test_valid(self):
        self.assertEqual(self.problems(task("a-1"), task("a-2", order="2"), task("b-1", lane="B")), [])

    def test_each_rule(self):
        self.assertTrue(any("status" in p for p in self.problems(task("a-1", status="doing"))))
        self.assertTrue(any("lane" in p for p in self.problems(task("a-1", lane="F"))))
        self.assertTrue(any("order" in p for p in self.problems(task("a-1", order=""))))
        self.assertTrue(any("needs" in p for p in self.problems(task("a-1", status="blocked", order=""))))
        self.assertTrue(any("updated" in p for p in self.problems(task("a-1", updated="12-05 07:00"))))
        self.assertTrue(any("heading" in p for p in self.problems(task("a-1", body="# other: x"))))
        self.assertTrue(any("file name" in p for p in self.problems(("b-9.md", task("a-1")[1]))))
        self.assertTrue(any("also used" in p for p in self.problems(task("a-1"), task("a-2"))))

    def test_same_order_in_other_lane_or_closed_is_fine(self):
        self.assertEqual(self.problems(task("a-1"), task("b-1", lane="B"), task("a-2", status="done", order="1")), [])


class OrderAndBoardTest(unittest.TestCase):
    def test_lane_order_and_groups(self):
        ts, _ = tasks.tasks_from([task("a-2", order="2"), task("a-1", status="fix", order="1"),
                                  task("a-3", status="blocked", order="", needs="the GPU queue"),
                                  task("a-4", status="parked", order=""), task("a-5", status="done", order="")])
        opened, blocked, parked = tasks.lane_tasks(ts, "A")
        self.assertEqual([m["id"] for m, _, _ in opened], ["a-1", "a-2"])
        self.assertEqual([m["id"] for m, _, _ in blocked], ["a-3"])
        self.assertEqual([m["id"] for m, _, _ in parked], ["a-4"])
        text = tasks.board(ts, "Needed first.")
        self.assertIn("**Now:** Needed first.", text)
        self.assertLess(text.index("a-1: a task"), text.index("a-2: a task"))
        self.assertIn("Blocked: [a-3](tasks/a-3.md): needs the GPU queue", text)
        self.assertNotIn("a-5: a task", text)
        self.assertEqual(text, tasks.board(ts, "Needed first."))   # deterministic

    def test_now_note(self):
        self.assertEqual(tasks.now_note("# Shelf\n\n## Now\nFirst line\nsecond.\n\n## Fields\nx"), "First line second.")
        self.assertEqual(tasks.now_note("# Shelf"), "")


class JudgeTest(unittest.TestCase):
    updated = tasks.when("2026-12-04 23:00")

    def test_no_branch_or_branch_at_origin_is_to_do(self):
        self.assertEqual(tasks.judge(None, "", False, self.updated), "to do")
        self.assertEqual(tasks.judge(self.updated + 600, "Lane budget", True, self.updated), "to do")

    def test_commit_after_the_request_is_committed(self):
        self.assertEqual(tasks.judge(self.updated + 60, "Fix it", False, self.updated), "committed")

    def test_older_commit_means_the_fix_is_still_to_do(self):
        # A rebase keeps author dates, so the first attempt stays older than Claude's fix request.
        self.assertEqual(tasks.judge(self.updated - 60, "First attempt", False, self.updated), "to do")

    def test_newer_commit_without_the_report_is_in_progress(self):
        # 12-05: Lane D's seed commit (required before its draw) read as "committed" and the lane went idle.
        self.assertTrue(tasks.judge(self.updated + 60, "Predeclare the seed", False, self.updated,
                                    has_report=False).startswith("in progress"))

    def test_wip_is_in_progress(self):
        self.assertEqual(tasks.judge(self.updated + 60, "WIP page-view-1: x", False, self.updated),
                         "in progress (WIP commit)")


class ShelfTest(unittest.TestCase):
    def test_repository_shelf_is_valid_and_board_current(self):
        folder = tasks.ROOT / tasks.TASKS
        if not folder.exists():
            self.skipTest("no task shelf yet")
        ts, problems = tasks.tasks_from(tasks.load_dir(folder))
        self.assertEqual(problems, [])
        readme = (tasks.ROOT / tasks.README).read_text(encoding="utf-8")
        self.assertEqual((tasks.ROOT / tasks.BOARD).read_text(encoding="utf-8"), tasks.board(ts, tasks.now_note(readme)))


if __name__ == "__main__":
    unittest.main()
