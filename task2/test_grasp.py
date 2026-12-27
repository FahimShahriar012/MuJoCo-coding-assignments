import unittest
from grasp import grasp_success, run_trial

class GraspTests(unittest.TestCase):
    def test_success_threshold_and_empty_samples(self):
        self.assertTrue(grasp_success(.025, [.08, .09, .085]))
        self.assertFalse(grasp_success(.025, [.09, .04, .025]))
        self.assertFalse(grasp_success(.025, []))
    def test_centered_trial_contacts_both_pads_and_lifts(self):
        row = run_trial(0.0, 0.0)
        self.assertTrue(row["left_contact"] and row["right_contact"])
        self.assertTrue(row["success"])
    def test_far_trial_fails(self):
        row = run_trial(.07, 0.0)
        self.assertFalse(row["success"])
        self.assertFalse(row["left_contact"] or row["right_contact"])

if __name__ == "__main__": unittest.main()
