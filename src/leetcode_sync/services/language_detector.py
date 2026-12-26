"""Conservative language detector for LeetCode submission code.

Returns the detected language name (lowercase), or None when uncertain.

This is a fallback only. Authoritative LeetCode metadata is preferred;
the current GraphQL queries do not return a language field, and the
REST endpoint is blocked by Cloudflare from Python. When no signal is
strong enough to identify a single language with confidence, None is
returned so the caller can decide what to do (e.g. mark "unknown" and
continue, or skip publishing).
"""

import re


class LanguageDetector:

    # Each signal: (language, regex pattern, weight).
    # Patterns are matched against the raw code. We intentionally do not
    # strip comments first, because naive comment removal can destroy
    # C/C++ #include directives. Patterns are chosen to be specific
    # enough that comment false positives are unlikely.
    #
    # Weight guide:
    #   3 = strong signal, sufficient alone to identify the language
    #   2 = medium signal, needs at least one other signal to reach threshold
    #   1 = weak signal, needs multiple others
    _SIGNALS = [
        # Python: `class Solution:` with trailing colon is unique to Python.
        ("python", r"^\s*class\s+Solution\s*:", 3),
        ("python", r"^\s*def\s+\w+\s*\(", 2),
        ("python", r"\bfrom\s+typing\s+import\b", 2),
        ("python", r"\bimport\s+typing\b", 2),

        # Java: `import java.` is Java-specific. `class Solution {` is
        # shared with C++/C# so it carries less weight.
        ("java", r"\bimport\s+java\.\w+", 3),
        ("java", r"^\s*class\s+Solution\s*\{", 1),
        ("java", r"\bpublic\s+(static\s+)?\w+\s+\w+\s*\(", 1),

        # C / C++: `#include <` is C/C++-specific.
        ("cpp", r"#include\s*<", 3),
        ("cpp", r"^\s*class\s+Solution\s*\{", 1),
        ("cpp", r"\bpublic\s*:", 2),

        # JavaScript.
        ("javascript", r"\bfunction\s+\w+\s*\(", 2),
        ("javascript", r"\bvar\s+\w+\s*=\s*function\s*\(", 3),
        ("javascript", r"\bmodule\.exports\b|\bexports\.\w+", 2),

        # Go.
        ("go", r"^\s*package\s+(main|solution)\b", 3),
        ("go", r"^\s*func\s+\w+\s*\(", 2),
        ("go", r"^\s*import\s*\(", 2),

        # C#: `using System;` is C#-specific.
        ("csharp", r"\busing\s+System\s*;", 3),
        ("csharp", r"\bpublic\s+class\s+Solution\b", 2),
        ("csharp", r"\bpublic\s+\w+\s+\w+\s*\(", 1),

        # Kotlin.
        ("kotlin", r"\bfun\s+\w+\s*\(", 2),
        ("kotlin", r"^\s*class\s+Solution\b", 1),
        ("kotlin", r"^\s*import\s+", 1),

        # Swift.
        ("swift", r"\bfunc\s+\w+\s*\(", 2),
        ("swift", r"^\s*class\s+Solution\b", 1),
        ("swift", r"^\s*import\s+", 1),

        # Ruby: `end` as a standalone keyword is Ruby-specific in the
        # LeetCode context (other brace languages use `}`).
        ("ruby", r"^\s*require\s+['\"]", 3),
        ("ruby", r"^\s*def\s+\w+", 2),
        ("ruby", r"^\s*end\b", 2),

        # Rust: `impl Solution` is Rust-specific.
        ("rust", r"^\s*impl\s+Solution\b", 3),
        ("rust", r"\bfn\s+\w+\s*\(", 2),
        ("rust", r"^\s*use\s+", 1),

        # Scala: `object Solution` is Scala-specific.
        ("scala", r"^\s*object\s+Solution\b", 3),
        ("scala", r"^\s*class\s+Solution\b", 1),
        ("scala", r"\bdef\s+\w+\s*\(", 1),
    ]

    # Minimum weighted score required to report a language.
    _MIN_SCORE = 3

    def detect(self, code):
        """Detect the programming language of a LeetCode solution snippet.

        Args:
            code: Source code string, or None/empty.

        Returns:
            Lowercase language name (e.g. "python", "java", "cpp") or
            None when no single language can be identified with confidence.
        """
        if not code:
            return None

        stripped = code.strip()
        if not stripped:
            return None

        scores = {}
        for language, pattern, weight in self._SIGNALS:
            if re.search(pattern, stripped, re.MULTILINE):
                scores[language] = scores.get(language, 0) + weight

        if not scores:
            return None

        max_score = max(scores.values())
        top_languages = [
            lang for lang, score in scores.items() if score == max_score
        ]

        # Conservative: only return a language when there is a clear,
        # unique winner with sufficient confidence.
        if len(top_languages) == 1 and max_score >= self._MIN_SCORE:
            return top_languages[0]

        return None
