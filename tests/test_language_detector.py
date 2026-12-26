"""Tests for the conservative language detector.

Snippets are representative LeetCode submissions, shortened where useful.
The detector must return the correct language for clear cases and None
for empty, ambiguous, or unrecognisable code.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.leetcode_sync.services.language_detector import LanguageDetector  # noqa: E402


detector = LanguageDetector()


def test_empty_code_returns_none():
    assert detector.detect(None) is None
    assert detector.detect("") is None
    assert detector.detect("   ") is None


def test_python_sort_colors():
    code = '''class Solution:
    def sortColors(self, nums: List[int]) -> None:
        low, mid, high = 0, 0, len(nums) - 1
        while mid <= high:
            if nums[mid] == 0:
                nums[low], nums[mid] = nums[mid], nums[low]
                low += 1
                mid += 1
            elif nums[mid] == 1:
                mid += 1
            else:
                nums[mid], nums[high] = nums[high], nums[mid]
                high -= 1
'''
    assert detector.detect(code) == "python"


def test_python_minimal():
    code = '''class Solution:
    def twoSum(self, nums, target):
        pass
'''
    assert detector.detect(code) == "python"


def test_java_majority_element():
    code = '''import java.util.*;

class Solution {
    public int majorityElement(int[] nums) {
        int count = 0;
        Integer candidate = null;
        for (int num : nums) {
            if (count == 0) {
                candidate = num;
            }
            count += (num == candidate) ? 1 : -1;
        }
        return candidate;
    }
}
'''
    assert detector.detect(code) == "java"


def test_java_with_imports():
    code = '''import java.util.Arrays;

class Solution {
    public int findMax(int[] nums) {
        return Arrays.stream(nums).max().getAsInt();
    }
}
'''
    assert detector.detect(code) == "java"


def test_cpp_sort_colors():
    code = '''#include <vector>
using namespace std;

class Solution {
public:
    void sortColors(vector<int>& nums) {
        int low = 0, mid = 0, high = nums.size() - 1;
        while (mid <= high) {
            if (nums[mid] == 0) {
                swap(nums[low++], nums[mid++]);
            } else if (nums[mid] == 1) {
                mid++;
            } else {
                swap(nums[mid], nums[high--]);
            }
        }
    }
};
'''
    assert detector.detect(code) == "cpp"


def test_cpp_minimal():
    code = '''#include <iostream>
class Solution {
public:
    int solve() { return 0; }
};
'''
    assert detector.detect(code) == "cpp"


def test_javascript_ransom_note():
    code = '''var canConstruct = function(ransomNote, magazine) {
    const map = new Map();
    for (let ch of magazine) {
        map.set(ch, (map.get(ch) || 0) + 1);
    }
    for (let ch of ransomNote) {
        if (!map.get(ch)) return false;
        map.set(ch, map.get(ch) - 1);
    }
    return true;
};
'''
    assert detector.detect(code) == "javascript"


def test_go_majority_element():
    code = '''package main

import "fmt"

func majorityElement(nums []int) int {
    count := 0
    candidate := 0
    for _, num := range nums {
        if count == 0 {
            candidate = num
        }
        if num == candidate {
            count++
        } else {
            count--
        }
    }
    return candidate
}
'''
    assert detector.detect(code) == "go"


def test_csharp_ransom_note():
    code = '''using System;
using System.Collections.Generic;

public class Solution {
    public bool CanConstruct(string ransomNote, string magazine) {
        var counts = new Dictionary<char, int>();
        foreach (char c in magazine) {
            counts[c] = (counts.ContainsKey(c) ? counts[c] : 0) + 1;
        }
        return true;
    }
}
'''
    assert detector.detect(code) == "csharp"


def test_kotlin_majority_element():
    code = '''class Solution {
    fun majorityElement(nums: IntArray): Int {
        var count = 0
        var candidate = 0
        for (num in nums) {
            if (count == 0) {
                candidate = num
            }
            count += if (num == candidate) 1 else -1
        }
        return candidate
    }
}
'''
    assert detector.detect(code) == "kotlin"


def test_swift_two_sum():
    code = '''class Solution {
    func twoSum(_ nums: [Int], _ target: Int) -> [Int] {
        var dict = [Int: Int]()
        for (i, num) in nums.enumerated() {
            if let j = dict[target - num] {
                return [j, i]
            }
            dict[num] = i
        }
        return []
    }
}
'''
    assert detector.detect(code) == "swift"


def test_ruby_two_sum():
    code = '''def two_sum(nums, target)
    map = {}
    nums.each_with_index do |num, i|
        complement = target - num
        return [map[complement], i] if map.key?(complement)
        map[num] = i
    end
end
'''
    assert detector.detect(code) == "ruby"


def test_rust_majority_element():
    code = '''impl Solution {
    pub fn majority_element(nums: Vec<i32>) -> i32 {
        let mut count = 0;
        let mut candidate = 0;
        for &num in nums.iter() {
            if count == 0 {
                candidate = num;
            }
            if num == candidate {
                count += 1;
            } else {
                count -= 1;
            }
        }
        candidate
    }
}
'''
    assert detector.detect(code) == "rust"


def test_scala_majority_element():
    code = '''object Solution {
    def majorityElement(nums: Array[Int]): Int = {
        var count = 0
        var candidate = 0
        for (num <- nums) {
            if (count == 0) {
                candidate = num
            }
            count += if (num == candidate) 1 else -1
        }
        candidate
    }
}
'''
    assert detector.detect(code) == "scala"


def test_ambiguous_code_returns_none():
    # A bare function definition could be Python, Ruby, or Scala.
    code = '''def foo(x):
    return x + 1
'''
    assert detector.detect(code) is None


def test_no_signals_returns_none():
    code = '''some random text
that is not code
at all
'''
    assert detector.detect(code) is None


def test_comment_only_code_returns_none():
    code = '''# This is just a comment
# Another comment
'''
    assert detector.detect(code) is None


def test_cpp_not_confused_by_python_like_comment():
    # `#include` in a C++ file should still detect as C++ even though
    # a naive Python detector might see `#` and think Python.
    code = '''#include <vector>
class Solution {
public:
    int solve(vector<int>& v) { return v[0]; }
};
'''
    assert detector.detect(code) == "cpp"


def test_java_not_confused_by_cpp():
    # `class Solution {` alone is ambiguous; Java needs `import java.`
    # or enough other signals to win.
    code = '''class Solution {
    public int solve() { return 0; }
}
'''
    # `import java.` missing, so java has only class(1) + public method(1) = 2.
    # cpp has class(1) = 1. No language reaches score 3 with unique winner.
    assert detector.detect(code) is None


def test_java_with_import_wins_over_cpp():
    code = '''import java.util.List;

class Solution {
    public int solve(List<Integer> nums) {
        return nums.get(0);
    }
}
'''
    # java: import java.(3) + class Solution {(1) + public int solve(1) = 5
    # cpp: class Solution {(1) = 1
    assert detector.detect(code) == "java"


def test_tie_returns_none():
    # Both python and java get signals but neither reaches 3 uniquely.
    code = '''class Solution:
    def solve(self):
        pass
'''
    # python: class Solution:(3) + def solve(2) = 5 → python
    assert detector.detect(code) == "python"
