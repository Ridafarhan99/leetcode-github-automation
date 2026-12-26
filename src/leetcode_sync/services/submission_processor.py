from src.leetcode_sync.leetcode.client import LeetCodeClient
from src.leetcode_sync.database.state_store import StateStore
from src.leetcode_sync.services.language_detector import LanguageDetector


class SubmissionProcessor:

    def __init__(self):
        self.leetcode_client = LeetCodeClient()
        self.state_store = StateStore()
        self.language_detector = LanguageDetector()

    def get_latest_accepted_submissions(self, username, limit=5):

        submissions = self.leetcode_client.get_recent_accepted_submissions(
            username=username, limit=limit
        )

        processed_submissions = []

        for submission in submissions:

            submission_id = submission["id"]

            # Skip submissions already completed
            if self.state_store.is_processed(submission_id):
                continue

            details = self.leetcode_client.get_submission_details(
                submission_id=submission_id
            )

            if not details:
                continue

            if details.get("statusDisplay") != "Accepted":
                continue

            code = details["code"]

            processed_submission = {
                "submission_id": submission_id,
                "problem_name": submission["title"],
                "problem_slug": submission["titleSlug"],
                "timestamp": submission["timestamp"],
                "status": details["statusDisplay"],
                "code": code,
                "language": self.language_detector.detect(code),
            }

            # Save as pending before further processing
            self.state_store.save_submission(processed_submission)

            processed_submissions.append(processed_submission)

        return processed_submissions
