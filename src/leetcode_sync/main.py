from config.settings import LEETCODE_USERNAME
from leetcode.client import LeetCodeClient


def main():

    client = LeetCodeClient()

    print("Connecting to LeetCode...")

    submissions = client.get_recent_accepted_submissions(
        username=LEETCODE_USERNAME, limit=5
    )

    print(f"\nFound {len(submissions)} recent accepted submissions.\n")

    for submission in submissions:

        print("-----------------------------")
        print(f"ID: {submission['id']}")
        print(f"Problem: {submission['title']}")
        print(f"Slug: {submission['titleSlug']}")
        print(f"Timestamp: {submission['timestamp']}")


if __name__ == "__main__":
    main()
