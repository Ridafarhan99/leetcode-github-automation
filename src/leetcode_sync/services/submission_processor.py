from src.leetcode_sync.leetcode.client import LeetCodeClient


class SubmissionProcessor:

    def __init__(self):
        self.leetcode_client = LeetCodeClient()

    def get_latest_accepted_submissions(self, username, limit=5):

        submissions = self.leetcode_client.get_recent_accepted_submissions(
            username=username, limit=limit
        )

        processed_submissions = []

        for submission in submissions:

            details = self.leetcode_client.get_submission_details(
                submission_id=submission["id"]
            )

            if not details:
                continue

            if details.get("statusDisplay") != "Accepted":
                continue

            processed_submissions.append(
                {
                    "submission_id": submission["id"],
                    "problem_name": submission["title"],
                    "problem_slug": submission["titleSlug"],
                    "timestamp": submission["timestamp"],
                    "status": details["statusDisplay"],
                    "code": details["code"],
                }
            )

        return processed_submissions
