"""Verify order isolation, queue timing, and handoffs through the zipapp."""

from pathlib import Path
import subprocess
import tempfile
import unittest
import zipapp


ROOT = Path(__file__).resolve().parents[1]


class TraceTests(unittest.TestCase):
    """Check traces and errors from the installed entry point."""

    def setUp(self):
        """Install the zipapp outside the checkout."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.app = self.directory / "print-order-trace"
        zipapp.create_archive(ROOT / "src", self.app, interpreter="/usr/bin/env python3.12")

    def invoke(self, *args):
        """Run the installed command with a separate working directory."""
        return subprocess.run(
            [self.app, *args], cwd=self.directory, capture_output=True, text=True, timeout=5,
        )

    def test_interleaved_orders_keep_their_own_timing_and_parent(self):
        """Check each order against independent expected timings and span links."""
        first = self.invoke("42")
        other = self.invoke("84")
        self.assertEqual((first.returncode, other.returncode), (0, 0), (first.stderr, other.stderr))
        self.assertEqual(first.stdout, (ROOT / "examples/order-42.txt").read_text())
        self.assertEqual(
            other.stdout,
            "Order 84\nlayout-check: wait=2s run=4s span=84/layout-check [root]\n"
            "print: wait=6s run=4s span=84/print [parent=84/layout-check]\n",
        )

    def test_missing_context_keeps_both_stages(self):
        """Show the missing parent while retaining the stages and durations."""
        response = self.invoke("42", "--drop-context")
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertEqual(response.stdout, (ROOT / "examples/order-42-gap.txt").read_text())

    def test_unknown_order_fails(self):
        """Reject an order without any recorded stages."""
        response = self.invoke("999")
        self.assertEqual(response.returncode, 2)
        self.assertIn("unknown order 999", response.stderr)
        self.assertEqual(response.stdout, "")


if __name__ == "__main__":
    unittest.main()
