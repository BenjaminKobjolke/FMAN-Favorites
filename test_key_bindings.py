import json
import unittest
from pathlib import Path


ROOT = Path(__file__).parent


class KeyBindingTests(unittest.TestCase):
    def test_windows_hot_directory_bindings_use_physical_digits(self):
        bindings = json.loads((ROOT / "Key Bindings (Windows).json").read_text())
        hot_dir_bindings = [
            binding for binding in bindings
            if binding["command"] in {"set_hot_dir", "go_to_hot_dir"}
        ]

        expected = [
            ("set_hot_dir", {"dirNum": slot}, [f"Ctrl+Shift+Digit{slot + 1}"])
            for slot in range(4)
        ] + [
            ("go_to_hot_dir", {"dirNum": slot}, [f"Alt+Digit{slot + 1}"])
            for slot in range(4)
        ]
        actual = [
            (binding["command"], binding["args"], binding["keys"])
            for binding in hot_dir_bindings
        ]

        self.assertEqual(expected, actual)

    def test_general_hot_directory_bindings_keep_logical_digits(self):
        bindings = json.loads((ROOT / "Key Bindings.json").read_text())
        hot_dir_bindings = [
            binding for binding in bindings
            if binding["command"] in {"set_hot_dir", "go_to_hot_dir"}
        ]

        expected = [
            ("set_hot_dir", {"dirNum": slot}, [f"Cmd+{slot + 1}"])
            for slot in range(4)
        ] + [
            ("go_to_hot_dir", {"dirNum": slot}, [f"Alt+{slot + 1}"])
            for slot in range(4)
        ]
        actual = [
            (binding["command"], binding["args"], binding["keys"])
            for binding in hot_dir_bindings
        ]

        self.assertEqual(expected, actual)


if __name__ == "__main__":
    unittest.main()
