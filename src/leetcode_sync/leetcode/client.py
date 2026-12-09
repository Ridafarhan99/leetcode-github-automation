import requests
from config.settings import BASE_URL


class LeetCodeClient:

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

        response = requests.post(
            BASE_URL,
            json={"query": query, "variables": variables},
            headers={
                "Content-Type": "application/json",
                "Referer": "https://leetcode.com",
                "User-Agent": "Mozilla/5.0",
            },
            timeout=20,
        )

        response.raise_for_status()

        result = response.json()

        if result.get("errors"):
            raise RuntimeError(f"LeetCode API error: {result['errors']}")

        data = result.get("data") or {}

        return data.get("recentAcSubmissionList") or []
