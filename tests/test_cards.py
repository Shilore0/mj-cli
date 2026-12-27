import io
import unittest
from contextlib import redirect_stdout

from mj import cli


class CardTests(unittest.TestCase):
    def output(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(list(args)), 0)
        return out.getvalue()

    def test_sequence(self):
        lines = self.output("DOOM", "rdj", "Thor", "hang", "--repeat", "2",
                            "--pick-only").splitlines()
        self.assertEqual([line.split()[0] for line in lines],
                         ["doom", "rdj", "thor", "hang"] * 2)

    def test_cards(self):
        listing = self.output("--list")
        for key in ("doom", "rdj", "thor"):
            self.assertIn(key, listing)
            self.assertIn("sound  : off", self.output(key, "--audio", "--explain"))
            self.assertNotIn("\x1b", self.output(key))
            self.assertIn(key.upper(), self.output(key, "--force"))

    def test_random_pool(self):
        lines = self.output("--seed", "5", "--repeat", "50", "--pick-only")
        self.assertEqual({line.split()[0] for line in lines.splitlines()}, {"hang", "pose"})
