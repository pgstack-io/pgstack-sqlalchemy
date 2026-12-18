import asyncio
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pgstack_sqlalchemy as lib
from pgstack_sqlalchemy import PgStack, PgStackFastAPIMiddleware


def run_hook(statement):
    return lib.__dict__["__pass_pgstack_context"](None, None, statement, (), None, False)


class ContextCommentTest(unittest.TestCase):
    def setUp(self):
        PgStack._context_var.set(None)

    def test_appends_context_to_writes(self):
        PgStack.set_context({"user_id": 1})
        for sql in ("INSERT INTO t VALUES (1)", "update t set a = 1", "DELETE FROM t"):
            statement, _ = run_hook(sql)
            self.assertTrue(statement.startswith(sql + " /*PgStack "))
            self.assertTrue(statement.endswith(" PgStack*/"))
            payload = json.loads(statement[len(sql) + len(" /*PgStack "):-len(" PgStack*/")])
            self.assertEqual(payload, {"user_id": 1, "SQL": sql})

    def test_leaves_reads_untouched(self):
        PgStack.set_context({"user_id": 1})
        self.assertEqual(run_hook("SELECT 1")[0], "SELECT 1")

    def test_leaves_statements_untouched_without_context(self):
        self.assertEqual(run_hook("INSERT INTO t VALUES (1)")[0], "INSERT INTO t VALUES (1)")


class MigrationTest(unittest.TestCase):
    def test_upgrade_and_downgrade_execute_sql(self):
        for method in (PgStack.migration_upgrade, PgStack.migration_downgrade):
            conn = mock.Mock()
            with mock.patch.object(lib.op, "get_bind", create=True, return_value=conn):
                method()
            conn.execute.assert_called_once()


class MiddlewareTest(unittest.TestCase):
    def test_sets_context_from_request(self):
        seen = {}

        async def call_next(request):
            seen["context"] = PgStack._context_var.get(None)
            return "response"

        middleware = PgStackFastAPIMiddleware(mock.Mock(), lambda request: {"path": request.path})
        response = asyncio.run(middleware.dispatch(mock.Mock(path="/todos"), call_next))
        self.assertEqual(response, "response")
        self.assertEqual(seen["context"], {"path": "/todos"})


if __name__ == "__main__":
    unittest.main()
