import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_matrix.py"


class BuildMatrixTests(unittest.TestCase):
    def run_list(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "matrix.yaml"
            path.write_text(content)
            return subprocess.run(
                ["python3", str(SCRIPT), "list"],
                env={**os.environ, "build_matrix": str(path)},
                capture_output=True,
                text=True,
            )

    def test_include_overlays_and_new_combinations(self):
        result = self.run_list("""\
board: [board_a, board_b]
shield: [left, right]
include:
  - board: board_a
    snippet: debug
  - board: board_c
    shield: reset
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(result.stdout.splitlines()), {
            "board_a\tleft\tdebug", "board_a\tright\tdebug",
            "board_b\tleft", "board_b\tright", "board_c\treset",
        })

    def test_invalid_cmake_quoting_is_reported(self):
        result = self.run_list("include:\n  - board: board_a\n    cmake-args: \"-DNAME='unterminated\"\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid cmake-args", result.stderr)

    def test_unsafe_artifact_name_is_rejected(self):
        result = self.run_list("include:\n  - board: board_a\n    artifact-name: ../outside\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid artifact name", result.stderr)


if __name__ == "__main__":
    unittest.main()
