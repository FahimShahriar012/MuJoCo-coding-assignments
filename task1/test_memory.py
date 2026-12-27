import tempfile
import unittest
from pathlib import Path
import memory

class MemoryTests(unittest.TestCase):
    def setUp(self): memory.memory.clear()
    def test_observation_is_copied_and_recalled(self):
        p = [-.2, 0.0, .045]; memory.update_memory({"mug": p}, 0)
        p[0] = 99
        self.assertEqual(memory.recall("mug"), [-.2, 0.0, .045])
    def test_missing_object_keeps_position_and_time_but_hides(self):
        memory.update_memory({"mug": [1, 2, 3]}, 0)
        memory.update_memory({}, 1)
        self.assertEqual(memory.memory["mug"], {"position": [1, 2, 3], "visible": False, "last_seen": 0.0})
    def test_reappearance_updates_position_and_time(self):
        memory.update_memory({"mug": [1, 2, 3]}, 0)
        memory.update_memory({"mug": [4, 5, 6]}, 2)
        self.assertEqual(memory.memory["mug"], {"position": [4, 5, 6], "visible": True, "last_seen": 2.0})
    def test_save_load_and_unknown_recall(self):
        memory.update_memory({"mug": [1, 2, 3]}, 0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "memory.json"; memory.save_memory(path)
            expected = dict(memory.memory); memory.memory.clear(); memory.load_memory(path)
            self.assertEqual(memory.memory, expected)
            self.assertIsNone(memory.recall("unknown"))

if __name__ == "__main__": unittest.main()
