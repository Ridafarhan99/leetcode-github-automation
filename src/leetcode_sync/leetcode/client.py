import requests
from src.leetcode_sync.config.settings import (
    BASE_URL,
    LEETCODE_SESSION,
    LEETCODE_CSRF_TOKEN,
)


class LeetCodeClient:

    def __init__(self):
        self.session = requests.Session()

        self.session.cookies.set(
            "LEETCODE_SESSION", LEETCODE_SESSION, domain="leetcode.com"
        )

        self.session.cookies.set(
            "csrftoken", LEETCODE_CSRF_TOKEN, domain="leetcode.com"
        )

        self.session.headers.update(
            {
                "Referer": "https://leetcode.com/",
                "Origin": "https://leetcode.com",
                "User-Agent": "Mozilla/5.0",
                "X-Csrftoken": LEETCODE_CSRF_TOKEN,
            }
        )

    # Existing functionality: recent accepted submissions
    def get_recent_accepted_submissions(self, username, limit=5):

        query = """
        query recentAcSubmissionList(
            $username: String!,
            $limit: Int!
        ) {
            recentAcSubmissionList(
                username: $username,
                limit: $limit
            ) {
                id
                title
                titleSlug
                timestamp
            }
        }
        """

        variables = {"username": username, "limit": limit}

        response = self.session.post(
            BASE_URL,
            json={"query": query, "variables": variables},
            timeout=20,
        )

        response.raise_for_status()

        result = response.json()

        if result.get("errors"):
            raise RuntimeError(f"LeetCode API error: {result['errors']}")

        data = result.get("data") or {}

        return data.get("recentAcSubmissionList") or []

    # New functionality: authenticated submission history
    def get_submissions(self, offset=0, limit=20):

        url = "https://leetcode.com/api/submissions/"

        params = {"offset": offset, "limit": limit}

        response = self.session.get(url, params=params, timeout=20)

        if response.status_code != 200:
            print("Status:", response.status_code)
            print("Server:", response.headers.get("Server"))
            print("Content-Type:", response.headers.get("Content-Type"))
            print("Response preview:", response.text[:250])

            response.raise_for_status()

        return response.json()

    def get_submission_details(self, submission_id):

        query = """
        query submissionDetails($submissionId: Int!) {
            submissionDetails(submissionId: $submissionId) {
                code
                runtime
                memory
                statusDisplay
            }
        }
        """

        variables = {"submissionId": int(submission_id)}

        response = self.session.post(
            BASE_URL, json={"query": query, "variables": variables}, timeout=20
        )

        response.raise_for_status()

        result = response.json()

        if result.get("errors"):
            raise RuntimeError(result["errors"])

        print("Full GraphQL response:", result)

        return result.get("data", {}).get("submissionDetails")

    def check_login(self):

        query = """
        query globalData {
            userStatus {
                isSignedIn
                username
            }
        }
        """

        response = self.session.post(BASE_URL, json={"query": query}, timeout=20)

        response.raise_for_status()

        result = response.json()

        print("Login status:", result)
