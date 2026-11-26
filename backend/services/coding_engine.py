import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# Safe Python AST check: allow standard algorithmic modules, block system/network/file primitives
BLOCKED_PYTHON_MODULES = {
    "os", "sys", "subprocess", "socket", "shutil", "pathlib", "ctypes",
    "importlib", "multiprocessing", "threading", "concurrent", "http",
    "urllib", "ftplib", "poplib", "imaplib", "smtplib", "telnetlib",
    "pickle", "marshal", "shelve", "tempfile", "glob", "pty", "fcntl",
    "signal", "resource", "webbrowser", "asyncio", "ssl", "sqlite3",
}

BLOCKED_PYTHON_CALLS = {
    "open", "eval", "exec", "compile", "__import__", "breakpoint",
    "globals", "locals", "vars", "dir", "getattr", "setattr", "delattr",
}


def get_runtime_capabilities() -> dict[str, Any]:
    python_exe = sys.executable
    has_java = bool(shutil.which("javac") and shutil.which("java"))
    has_c = bool(shutil.which("gcc"))
    return {
        "python": {"supported": bool(python_exe), "mode": "Local Restricted Python Sandbox"},
        "java": {
            "supported": has_java,
            "mode": "Local JDK (javac/java)" if has_java else "Unavailable (javac/java not installed locally)",
        },
        "c": {
            "supported": has_c,
            "mode": "Local GCC (gcc)" if has_c else "Unavailable (gcc not installed locally)",
        },
        "limitations": (
            "Code runs locally without paid third-party compiler APIs. "
            "Python uses AST import/builtin restrictions and a 3-second execution timeout. "
            "Java and C require local JDK (javac/java) or GCC (gcc) installed in system PATH."
        ),
    }


def _make_starters(py_code: str, java_code: str, c_code: str) -> dict[str, str]:
    return {"python": py_code.strip() + "\n", "java": java_code.strip() + "\n", "c": c_code.strip() + "\n"}


# 2 tailored coding questions per domain (1 Easy, 1 Medium)
DOMAIN_CODING_BANK: dict[str, list[dict[str, Any]]] = {
    "Python Developer": [
        {
            "id": "PY-E1",
            "title": "Word Frequency Counter",
            "difficulty": "Easy",
            "prompt": "Given a sentence on one line, print the count of unique words (case-insensitive, punctuation-free space-separated tokens) and the most frequent word separated by a space. If there is a tie, pick the lexicographically smallest word.",
            "input_format": "A single line of space-separated lowercase/mixed-case words.",
            "output_format": "Two values separated by a space: <unique_count> <most_frequent_word>",
            "examples": [
                {"input": "python java python api python", "output": "3 python"},
                {"input": "code build test build code", "output": "3 build"},
            ],
            "starter_code": _make_starters(
                '''
from collections import Counter

line = input().strip().lower().split()
# TODO: compute unique count and most frequent word (tie-break alphabetically)
counts = Counter(line)
best_word = sorted(counts.items(), key=lambda x: (-x[1], x[0]))[0][0]
print(len(counts), best_word)
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        if (!sc.hasNextLine()) return;
        String[] words = sc.nextLine().trim().toLowerCase().split("\\\\s+");
        Map<String, Integer> map = new HashMap<>();
        for (String w : words) {
            if (!w.isEmpty()) map.put(w, map.getOrDefault(w, 0) + 1);
        }
        String best = "";
        int bestCount = -1;
        for (Map.Entry<String, Integer> e : map.entrySet()) {
            if (e.getValue() > bestCount || (e.getValue() == bestCount && e.getKey().compareTo(best) < 0)) {
                bestCount = e.getValue();
                best = e.getKey();
            }
        }
        System.out.println(map.size() + " " + best);
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>
#include <ctype.h>

int main() {
    // Read line from stdin and print: <unique_count> <most_frequent_word>
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "python java python api python", "expected": "3 python", "is_sample": True},
                {"input": "code build test build code", "expected": "3 build", "is_sample": True},
                {"input": "FastAPI fastapi flask django", "expected": "3 fastapi", "is_sample": False},
                {"input": "alpha beta gamma", "expected": "3 alpha", "is_sample": False},
                {"input": "data data model model api", "expected": "3 data", "is_sample": False},
            ],
        },
        {
            "id": "PY-M1",
            "title": "Valid Balanced Brackets",
            "difficulty": "Medium",
            "prompt": "Given a string containing only '(', ')', '{', '}', '[' and ']', determine if the brackets are properly balanced and nested. Print VALID if balanced, otherwise print INVALID.",
            "input_format": "A single line containing a bracket string.",
            "output_format": "VALID or INVALID",
            "examples": [
                {"input": "{[()]}", "output": "VALID"},
                {"input": "{[(])}", "output": "INVALID"},
            ],
            "starter_code": _make_starters(
                '''
s = input().strip()
# Write your solution below
stack = []
pairs = {')': '(', '}': '{', ']': '['}
valid = True
for ch in s:
    if ch in '({[':
        stack.append(ch)
    elif ch in pairs:
        if not stack or stack.pop() != pairs[ch]:
            valid = False
            break
print("VALID" if valid and not stack else "INVALID")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.hasNextLine() ? sc.nextLine().trim() : "";
        Deque<Character> stack = new ArrayDeque<>();
        boolean ok = true;
        for (char c : s.toCharArray()) {
            if (c == '(' || c == '{' || c == '[') stack.push(c);
            else {
                if (stack.isEmpty()) { ok = false; break; }
                char top = stack.pop();
                if ((c == ')' && top != '(') || (c == '}' && top != '{') || (c == ']' && top != '[')) {
                    ok = false; break;
                }
            }
        }
        System.out.println((ok && stack.isEmpty()) ? "VALID" : "INVALID");
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>

int main() {
    char s[10005], st[10005];
    if (scanf("%10000s", s) != 1) return 0;
    int top = -1, ok = 1;
    for (int i = 0; s[i]; i++) {
        char c = s[i];
        if (c == '(' || c == '{' || c == '[') st[++top] = c;
        else {
            if (top < 0) { ok = 0; break; }
            char t = st[top--];
            if ((c == ')' && t != '(') || (c == '}' && t != '{') || (c == ']' && t != '[')) { ok = 0; break; }
        }
    }
    printf("%s\\n", (ok && top == -1) ? "VALID" : "INVALID");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "{[()]}", "expected": "VALID", "is_sample": True},
                {"input": "{[(])}", "expected": "INVALID", "is_sample": True},
                {"input": "((()))[]{}", "expected": "VALID", "is_sample": False},
                {"input": "([)]", "expected": "INVALID", "is_sample": False},
                {"input": "(((", "expected": "INVALID", "is_sample": False},
            ],
        },
    ],
    "Java Developer": [
        {
            "id": "JV-E1",
            "title": "Second Largest Distinct Element",
            "difficulty": "Easy",
            "prompt": "Given N integers, find and print the second largest distinct integer. If there is no second largest distinct integer, print -1.",
            "input_format": "First line: integer N. Second line: N space-separated integers.",
            "output_format": "Single integer representing the second largest distinct number or -1.",
            "examples": [
                {"input": "5\n10 20 4 45 45", "output": "20"},
                {"input": "3\n7 7 7", "output": "-1"},
            ],
            "starter_code": _make_starters(
                '''
n = int(input().strip())
nums = sorted(set(map(int, input().split())), reverse=True)
print(nums[1] if len(nums) >= 2 else -1)
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        TreeSet<Integer> set = new TreeSet<>(Collections.reverseOrder());
        for (int i = 0; i < n; i++) set.add(sc.nextInt());
        if (set.size() < 2) System.out.println(-1);
        else {
            Iterator<Integer> it = set.iterator();
            it.next();
            System.out.println(it.next());
        }
    }
}
                ''',
                '''
#include <stdio.h>
#include <limits.h>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    long long first = LLONG_MIN, second = LLONG_MIN;
    for (int i = 0; i < n; i++) {
        long long x;
        scanf("%lld", &x);
        if (x > first) { second = first; first = x; }
        else if (x < first && x > second) { second = x; }
    }
    if (second == LLONG_MIN) printf("-1\\n");
    else printf("%lld\\n", second);
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "5\n10 20 4 45 45", "expected": "20", "is_sample": True},
                {"input": "3\n7 7 7", "expected": "-1", "is_sample": True},
                {"input": "4\n-10 -5 -2 -20", "expected": "-5", "is_sample": False},
                {"input": "6\n100 99 98 100 99 50", "expected": "99", "is_sample": False},
                {"input": "1\n42", "expected": "-1", "is_sample": False},
            ],
        },
        {
            "id": "JV-M1",
            "title": "Two Sum Index Pair",
            "difficulty": "Medium",
            "prompt": "Given an array of N integers and a target sum T, find 0-based indices i < j such that arr[i] + arr[j] == T. Print 'i j'. If multiple exist, print the first valid pair found; if none exist, print '-1 -1'.",
            "input_format": "Line 1: N and T. Line 2: N space-separated integers.",
            "output_format": "Two integers i and j separated by space.",
            "examples": [
                {"input": "4 9\n2 7 11 15", "output": "0 1"},
                {"input": "3 10\n1 2 3", "output": "-1 -1"},
            ],
            "starter_code": _make_starters(
                '''
n, target = map(int, input().split())
arr = list(map(int, input().split()))
seen = {}
ans = (-1, -1)
for idx, val in enumerate(arr):
    need = target - val
    if need in seen:
        ans = (seen[need], idx)
        break
    if val not in seen:
        seen[val] = idx
print(ans[0], ans[1])
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), target = sc.nextInt();
        Map<Integer, Integer> seen = new HashMap<>();
        int a = -1, b = -1;
        for (int i = 0; i < n; i++) {
            int val = sc.nextInt();
            int need = target - val;
            if (seen.containsKey(need)) {
                a = seen.get(need); b = i; break;
            }
            seen.putIfAbsent(val, i);
        }
        System.out.println(a + " " + b);
    }
}
                ''',
                '''
#include <stdio.h>

int main() {
    int n, target;
    if (scanf("%d %d", &n, &target) != 2) return 0;
    int arr[1005];
    for (int i = 0; i < n; i++) scanf("%d", &arr[i]);
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (arr[i] + arr[j] == target) {
                printf("%d %d\\n", i, j);
                return 0;
            }
        }
    }
    printf("-1 -1\\n");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "4 9\n2 7 11 15", "expected": "0 1", "is_sample": True},
                {"input": "3 10\n1 2 3", "expected": "-1 -1", "is_sample": True},
                {"input": "5 6\n3 2 4 8 1", "expected": "1 2", "is_sample": False},
                {"input": "4 0\n-3 4 3 90", "expected": "0 2", "is_sample": False},
                {"input": "4 8\n4 4 1 2", "expected": "0 1", "is_sample": False},
            ],
        },
    ],
    "Full Stack Developer": [
        {
            "id": "FS-E1",
            "title": "API Slug Normalizer",
            "difficulty": "Easy",
            "prompt": "Convert a given page title string into a clean URL slug: lowercase all characters, replace non-alphanumeric sequences with a single hyphen '-', and strip leading/trailing hyphens.",
            "input_format": "A single line string title.",
            "output_format": "Normalized URL slug string.",
            "examples": [
                {"input": "  Full Stack: User Auth & API! ", "output": "full-stack-user-auth-api"},
                {"input": "React + FastAPI 2026", "output": "react-fastapi-2026"},
            ],
            "starter_code": _make_starters(
                '''
import re

title = input().strip().lower()
slug = re.sub(r"[^a-z0-9]+", "-", title).strip("-")
print(slug)
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String title = sc.hasNextLine() ? sc.nextLine().toLowerCase() : "";
        String slug = title.replaceAll("[^a-z0-9]+", "-").replaceAll("^-+|-+$", "");
        System.out.println(slug);
    }
}
                ''',
                '''
#include <stdio.h>
#include <ctype.h>

int main() {
    char s[1005], out[1005];
    if (!fgets(s, sizeof(s), stdin)) return 0;
    int k = 0, prev_dash = 1;
    for (int i = 0; s[i]; i++) {
        if (isalnum((unsigned char)s[i])) {
            out[k++] = (char)tolower((unsigned char)s[i]);
            prev_dash = 0;
        } else if (!prev_dash) {
            out[k++] = '-';
            prev_dash = 1;
        }
    }
    if (k > 0 && out[k - 1] == '-') k--;
    out[k] = '\\0';
    printf("%s\\n", out);
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "  Full Stack: User Auth & API! ", "expected": "full-stack-user-auth-api", "is_sample": True},
                {"input": "React + FastAPI 2026", "expected": "react-fastapi-2026", "is_sample": True},
                {"input": "---Hello___World---", "expected": "hello-world", "is_sample": False},
                {"input": "Node.js v20 REST/GraphQL", "expected": "node-js-v20-rest-graphql", "is_sample": False},
                {"input": "AI Interview Bot", "expected": "ai-interview-bot", "is_sample": False},
            ],
        },
        {
            "id": "FS-M1",
            "title": "API Rate Limiter Window",
            "difficulty": "Medium",
            "prompt": "Given N sorted request timestamps (in seconds) and a limit K per 10-second sliding window [t-9, t], print for each request either ALLOW or BLOCK (1 space separated on one line). Blocked requests do not count toward the window.",
            "input_format": "Line 1: N and K. Line 2: N space-separated sorted integer timestamps.",
            "output_format": "N space-separated tokens (ALLOW or BLOCK).",
            "examples": [
                {"input": "5 2\n1 2 5 11 12", "output": "ALLOW ALLOW BLOCK ALLOW ALLOW"},
                {"input": "4 3\n1 1 1 2", "output": "ALLOW ALLOW ALLOW BLOCK"},
            ],
            "starter_code": _make_starters(
                '''
from collections import deque

n, k = map(int, input().split())
times = list(map(int, input().split()))
q = deque()
res = []
for t in times:
    while q and q[0] < t - 9:
        q.popleft()
    if len(q) < k:
        q.append(t)
        res.append("ALLOW")
    else:
        res.append("BLOCK")
print(" ".join(res))
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), k = sc.nextInt();
        Deque<Integer> q = new ArrayDeque<>();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            int t = sc.nextInt();
            while (!q.isEmpty() && q.peekFirst() < t - 9) q.pollFirst();
            if (q.size() < k) {
                q.addLast(t);
                sb.append("ALLOW");
            } else {
                sb.append("BLOCK");
            }
            if (i + 1 < n) sb.append(" ");
        }
        System.out.println(sb.toString());
    }
}
                ''',
                '''
#include <stdio.h>

int main() {
    int n, k;
    if (scanf("%d %d", &n, &k) != 2) return 0;
    int q[1005], head = 0, tail = 0;
    for (int i = 0; i < n; i++) {
        int t; scanf("%d", &t);
        while (head < tail && q[head] < t - 9) head++;
        if (tail - head < k) {
            q[tail++] = t;
            printf("ALLOW");
        } else {
            printf("BLOCK");
        }
        if (i + 1 < n) printf(" ");
    }
    printf("\\n");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "5 2\n1 2 5 11 12", "expected": "ALLOW ALLOW BLOCK ALLOW ALLOW", "is_sample": True},
                {"input": "4 3\n1 1 1 2", "expected": "ALLOW ALLOW ALLOW BLOCK", "is_sample": True},
                {"input": "5 1\n1 5 10 11 25", "expected": "ALLOW BLOCK BLOCK ALLOW ALLOW", "is_sample": False},
                {"input": "3 2\n10 15 20", "expected": "ALLOW ALLOW ALLOW", "is_sample": False},
                {"input": "4 2\n0 3 9 10", "expected": "ALLOW ALLOW BLOCK ALLOW", "is_sample": False},
            ],
        },
    ],
    "Web Developer": [
        {
            "id": "WB-E1",
            "title": "Hex Color Validator",
            "difficulty": "Easy",
            "prompt": "Validate whether a given string is a valid CSS Hex color code. A valid hex color starts with '#' followed by either exactly 3 or exactly 6 hexadecimal digits (0-9, a-f, A-F). Print VALID or INVALID.",
            "input_format": "A single line string.",
            "output_format": "VALID or INVALID",
            "examples": [
                {"input": "#1E3A8A", "output": "VALID"},
                {"input": "#12G", "output": "INVALID"},
            ],
            "starter_code": _make_starters(
                '''
import re

s = input().strip()
print("VALID" if re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s) else "INVALID")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.hasNextLine() ? sc.nextLine().trim() : "";
        System.out.println(s.matches("#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})") ? "VALID" : "INVALID");
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>
#include <ctype.h>

int main() {
    char s[105];
    if (scanf("%100s", s) != 1) return 0;
    int len = (int)strlen(s);
    int ok = (s[0] == '#' && (len == 4 || len == 7));
    for (int i = 1; i < len && ok; i++) {
        if (!isxdigit((unsigned char)s[i])) ok = 0;
    }
    printf("%s\\n", ok ? "VALID" : "INVALID");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "#1E3A8A", "expected": "VALID", "is_sample": True},
                {"input": "#12G", "expected": "INVALID", "is_sample": True},
                {"input": "#fff", "expected": "VALID", "is_sample": False},
                {"input": "1E3A8A", "expected": "INVALID", "is_sample": False},
                {"input": "#12345", "expected": "INVALID", "is_sample": False},
            ],
        },
        {
            "id": "WB-M1",
            "title": "HTML Tag Balance Checker",
            "difficulty": "Medium",
            "prompt": "Given N HTML tag tokens (e.g., <div>, </div>, <p>, </p>), verify whether all opening and closing tags are properly nested and matched. Print BALANCED or UNBALANCED.",
            "input_format": "Line 1: N. Line 2: N space-separated tag tokens.",
            "output_format": "BALANCED or UNBALANCED",
            "examples": [
                {"input": "4\n<div> <p> </p> </div>", "output": "BALANCED"},
                {"input": "4\n<div> <p> </div> </p>", "output": "UNBALANCED"},
            ],
            "starter_code": _make_starters(
                '''
n = int(input().strip())
tags = input().split()
stack = []
ok = True
for t in tags:
    if t.startswith("</"):
        name = t[2:-1]
        if not stack or stack.pop() != name:
            ok = False
            break
    else:
        stack.append(t[1:-1])
print("BALANCED" if ok and not stack else "UNBALANCED")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        Deque<String> st = new ArrayDeque<>();
        boolean ok = true;
        for (int i = 0; i < n; i++) {
            String t = sc.next();
            if (t.startsWith("</")) {
                String name = t.substring(2, t.length() - 1);
                if (st.isEmpty() || !st.pop().equals(name)) ok = false;
            } else {
                st.push(t.substring(1, t.length() - 1));
            }
        }
        System.out.println((ok && st.isEmpty()) ? "BALANCED" : "UNBALANCED");
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    char st[100][32], tok[64];
    int top = -1, ok = 1;
    for (int i = 0; i < n; i++) {
        scanf("%60s", tok);
        int len = (int)strlen(tok);
        if (tok[1] == '/') {
            tok[len - 1] = '\\0';
            if (top < 0 || strcmp(st[top--], tok + 2) != 0) ok = 0;
        } else {
            tok[len - 1] = '\\0';
            strcpy(st[++top], tok + 1);
        }
    }
    printf("%s\\n", (ok && top == -1) ? "BALANCED" : "UNBALANCED");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "4\n<div> <p> </p> </div>", "expected": "BALANCED", "is_sample": True},
                {"input": "4\n<div> <p> </div> </p>", "expected": "UNBALANCED", "is_sample": True},
                {"input": "6\n<section> <h1> </h1> <p> </p> </section>", "expected": "BALANCED", "is_sample": False},
                {"input": "2\n</div> <div>", "expected": "UNBALANCED", "is_sample": False},
                {"input": "2\n<main> <nav>", "expected": "UNBALANCED", "is_sample": False},
            ],
        },
    ],
    "Data Science": [
        {
            "id": "DS-E1",
            "title": "Dataset Mean and Median",
            "difficulty": "Easy",
            "prompt": "Given N numbers, compute the arithmetic mean and median, each formatted to exactly 2 decimal places separated by a space.",
            "input_format": "Line 1: N. Line 2: N space-separated numbers.",
            "output_format": "<mean> <median> rounded to 2 decimal places.",
            "examples": [
                {"input": "5\n10 20 30 40 50", "output": "30.00 30.00"},
                {"input": "4\n10 20 30 50", "output": "27.50 25.00"},
            ],
            "starter_code": _make_starters(
                '''
n = int(input().strip())
nums = sorted(map(float, input().split()))
mean = sum(nums) / n
if n % 2 == 1:
    median = nums[n // 2]
else:
    median = (nums[n // 2 - 1] + nums[n // 2]) / 2.0
print(f"{mean:.2f} {median:.2f}")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] arr = new double[n];
        double sum = 0;
        for (int i = 0; i < n; i++) { arr[i] = sc.nextDouble(); sum += arr[i]; }
        Arrays.sort(arr);
        double median = (n % 2 == 1) ? arr[n / 2] : (arr[n / 2 - 1] + arr[n / 2]) / 2.0;
        System.out.printf(Locale.US, "%.2f %.2f%n", sum / n, median);
    }
}
                ''',
                '''
#include <stdio.h>
#include <stdlib.h>

int cmp(const void *a, const void *b) {
    double da = *(const double *)a, db = *(const double *)b;
    return (da > db) - (da < db);
}

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    double arr[1005], sum = 0;
    for (int i = 0; i < n; i++) { scanf("%lf", &arr[i]); sum += arr[i]; }
    qsort(arr, n, sizeof(double), cmp);
    double med = (n % 2 == 1) ? arr[n / 2] : (arr[n / 2 - 1] + arr[n / 2]) / 2.0;
    printf("%.2f %.2f\\n", sum / n, med);
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "5\n10 20 30 40 50", "expected": "30.00 30.00", "is_sample": True},
                {"input": "4\n10 20 30 50", "expected": "27.50 25.00", "is_sample": True},
                {"input": "6\n5 1 9 3 7 11", "expected": "6.00 6.00", "is_sample": False},
                {"input": "3\n2 2 8", "expected": "4.00 2.00", "is_sample": False},
                {"input": "1\n15", "expected": "15.00 15.00", "is_sample": False},
            ],
        },
        {
            "id": "DS-M1",
            "title": "Moving Average Smoothing",
            "difficulty": "Medium",
            "prompt": "Given N time-series values and a window size W, compute the simple moving average for each contiguous window of size W, formatted to 2 decimal places and separated by spaces.",
            "input_format": "Line 1: N and W. Line 2: N space-separated numbers.",
            "output_format": "(N - W + 1) space-separated averages rounded to 2 decimal places.",
            "examples": [
                {"input": "5 3\n2 4 6 8 10", "output": "4.00 6.00 8.00"},
                {"input": "4 2\n1 3 5 7", "output": "2.00 4.00 6.00"},
            ],
            "starter_code": _make_starters(
                '''
n, w = map(int, input().split())
arr = list(map(float, input().split()))
win_sum = sum(arr[:w])
out = [f"{win_sum / w:.2f}"]
for i in range(w, n):
    win_sum += arr[i] - arr[i - w]
    out.append(f"{win_sum / w:.2f}")
print(" ".join(out))
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), w = sc.nextInt();
        double[] a = new double[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextDouble();
        double sum = 0;
        for (int i = 0; i < w; i++) sum += a[i];
        StringBuilder sb = new StringBuilder();
        sb.append(String.format(Locale.US, "%.2f", sum / w));
        for (int i = w; i < n; i++) {
            sum += a[i] - a[i - w];
            sb.append(" ").append(String.format(Locale.US, "%.2f", sum / w));
        }
        System.out.println(sb.toString());
    }
}
                ''',
                '''
#include <stdio.h>

int main() {
    int n, w;
    if (scanf("%d %d", &n, &w) != 2) return 0;
    double a[1005], sum = 0;
    for (int i = 0; i < n; i++) scanf("%lf", &a[i]);
    for (int i = 0; i < w; i++) sum += a[i];
    printf("%.2f", sum / w);
    for (int i = w; i < n; i++) {
        sum += a[i] - a[i - w];
        printf(" %.2f", sum / w);
    }
    printf("\\n");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "5 3\n2 4 6 8 10", "expected": "4.00 6.00 8.00", "is_sample": True},
                {"input": "4 2\n1 3 5 7", "expected": "2.00 4.00 6.00", "is_sample": True},
                {"input": "5 1\n3 6 9 12 15", "expected": "3.00 6.00 9.00 12.00 15.00", "is_sample": False},
                {"input": "4 4\n10 20 30 40", "expected": "25.00", "is_sample": False},
                {"input": "6 3\n1 2 3 6 9 12", "expected": "2.00 3.67 6.00 9.00", "is_sample": False},
            ],
        },
    ],
    "Artificial Intelligence & Machine Learning": [
        {
            "id": "AI-E1",
            "title": "Binary Classification Accuracy",
            "difficulty": "Easy",
            "prompt": "Given N true binary labels (0/1) and N predicted labels (0/1), calculate the classification accuracy percentage rounded to 2 decimal places.",
            "input_format": "Line 1: N. Line 2: N true labels. Line 3: N predicted labels.",
            "output_format": "Accuracy percentage formatted to 2 decimal places (e.g., 80.00).",
            "examples": [
                {"input": "5\n1 0 1 1 0\n1 0 0 1 0", "output": "80.00"},
                {"input": "4\n1 1 0 0\n1 1 0 0", "output": "100.00"},
            ],
            "starter_code": _make_starters(
                '''
n = int(input().strip())
y_true = list(map(int, input().split()))
y_pred = list(map(int, input().split()))
correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
print(f"{(correct / n) * 100:.2f}")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] yt = new int[n];
        for (int i = 0; i < n; i++) yt[i] = sc.nextInt();
        int correct = 0;
        for (int i = 0; i < n; i++) if (sc.nextInt() == yt[i]) correct++;
        System.out.printf(Locale.US, "%.2f%n", (correct * 100.0) / n);
    }
}
                ''',
                '''
#include <stdio.h>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    int yt[1005], correct = 0, p;
    for (int i = 0; i < n; i++) scanf("%d", &yt[i]);
    for (int i = 0; i < n; i++) { scanf("%d", &p); if (p == yt[i]) correct++; }
    printf("%.2f\\n", (correct * 100.0) / n);
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "5\n1 0 1 1 0\n1 0 0 1 0", "expected": "80.00", "is_sample": True},
                {"input": "4\n1 1 0 0\n1 1 0 0", "expected": "100.00", "is_sample": True},
                {"input": "4\n1 0 1 0\n0 1 0 1", "expected": "0.00", "is_sample": False},
                {"input": "6\n1 1 1 0 0 0\n1 0 1 0 1 0", "expected": "66.67", "is_sample": False},
                {"input": "3\n1 0 1\n1 0 0", "expected": "66.67", "is_sample": False},
            ],
        },
        {
            "id": "AI-M1",
            "title": "Cosine Similarity Between Vectors",
            "difficulty": "Medium",
            "prompt": "Given two N-dimensional feature vectors A and B, compute their Cosine Similarity (A·B / (||A|| * ||B||)) rounded to 4 decimal places. If either vector has zero norm, print 0.0000.",
            "input_format": "Line 1: N. Line 2: N floats for vector A. Line 3: N floats for vector B.",
            "output_format": "Cosine similarity rounded to 4 decimal places.",
            "examples": [
                {"input": "3\n1 0 1\n1 0 1", "output": "1.0000"},
                {"input": "2\n1 0\n0 1", "output": "0.0000"},
            ],
            "starter_code": _make_starters(
                '''
import math

n = int(input().strip())
a = list(map(float, input().split()))
b = list(map(float, input().split()))
dot = sum(x * y for x, y in zip(a, b))
na = math.sqrt(sum(x * x for x in a))
nb = math.sqrt(sum(y * y for y in b))
sim = dot / (na * nb) if na > 0 and nb > 0 else 0.0
print(f"{sim:.4f}")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] a = new double[n], b = new double[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextDouble();
        for (int i = 0; i < n; i++) b[i] = sc.nextDouble();
        double dot = 0, na = 0, nb = 0;
        for (int i = 0; i < n; i++) {
            dot += a[i] * b[i]; na += a[i] * a[i]; nb += b[i] * b[i];
        }
        double denom = Math.sqrt(na) * Math.sqrt(nb);
        System.out.printf(Locale.US, "%.4f%n", denom > 0 ? dot / denom : 0.0);
    }
}
                ''',
                '''
#include <stdio.h>
#include <math.h>

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 0;
    double a[1005], b[1005], dot = 0, na = 0, nb = 0;
    for (int i = 0; i < n; i++) scanf("%lf", &a[i]);
    for (int i = 0; i < n; i++) scanf("%lf", &b[i]);
    for (int i = 0; i < n; i++) { dot += a[i] * b[i]; na += a[i] * a[i]; nb += b[i] * b[i]; }
    double d = sqrt(na) * sqrt(nb);
    printf("%.4f\\n", d > 0 ? dot / d : 0.0);
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "3\n1 0 1\n1 0 1", "expected": "1.0000", "is_sample": True},
                {"input": "2\n1 0\n0 1", "expected": "0.0000", "is_sample": True},
                {"input": "3\n1 2 3\n2 4 6", "expected": "1.0000", "is_sample": False},
                {"input": "2\n3 4\n4 3", "expected": "0.9600", "is_sample": False},
                {"input": "3\n0 0 0\n1 2 3", "expected": "0.0000", "is_sample": False},
            ],
        },
    ],
    "Software Testing": [
        {
            "id": "QA-E1",
            "title": "Test Suite Pass Rate Summary",
            "difficulty": "Easy",
            "prompt": "Given N test case execution statuses (PASS, FAIL, or SKIP), print three counts: <pass_count> <fail_count> <skip_count> and status READY if fail_count == 0 else BLOCKED.",
            "input_format": "Line 1: N. Line 2: N space-separated statuses.",
            "output_format": "<pass> <fail> <skip> <READY|BLOCKED>",
            "examples": [
                {"input": "4\nPASS PASS SKIP PASS", "output": "3 0 1 READY"},
                {"input": "3\nPASS FAIL PASS", "output": "2 1 0 BLOCKED"},
            ],
            "starter_code": _make_starters(
                '''
n = int(input().strip())
tokens = input().split()
p = tokens.count("PASS")
f = tokens.count("FAIL")
s = tokens.count("SKIP")
print(p, f, s, "READY" if f == 0 else "BLOCKED")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int p = 0, f = 0, s = 0;
        for (int i = 0; i < n; i++) {
            String t = sc.next();
            if (t.equals("PASS")) p++;
            else if (t.equals("FAIL")) f++;
            else if (t.equals("SKIP")) s++;
        }
        System.out.println(p + " " + f + " " + s + " " + (f == 0 ? "READY" : "BLOCKED"));
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>

int main() {
    int n, p = 0, f = 0, s = 0;
    if (scanf("%d", &n) != 1) return 0;
    char tok[16];
    for (int i = 0; i < n; i++) {
        scanf("%15s", tok);
        if (strcmp(tok, "PASS") == 0) p++;
        else if (strcmp(tok, "FAIL") == 0) f++;
        else if (strcmp(tok, "SKIP") == 0) s++;
    }
    printf("%d %d %d %s\\n", p, f, s, f == 0 ? "READY" : "BLOCKED");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "4\nPASS PASS SKIP PASS", "expected": "3 0 1 READY", "is_sample": True},
                {"input": "3\nPASS FAIL PASS", "expected": "2 1 0 BLOCKED", "is_sample": True},
                {"input": "5\nFAIL FAIL PASS SKIP PASS", "expected": "2 2 1 BLOCKED", "is_sample": False},
                {"input": "2\nSKIP SKIP", "expected": "0 0 2 READY", "is_sample": False},
                {"input": "1\nPASS", "expected": "1 0 0 READY", "is_sample": False},
            ],
        },
        {
            "id": "QA-M1",
            "title": "Password Policy Validator",
            "difficulty": "Medium",
            "prompt": "Write an automated validation rule for a password string: must be at least 8 characters, contain at least 1 uppercase letter, 1 lowercase letter, 1 digit, 1 special character from '@#$%!&*', and no spaces. Print PASS or FAIL.",
            "input_format": "A single line password string.",
            "output_format": "PASS or FAIL",
            "examples": [
                {"input": "Portal@2026", "output": "PASS"},
                {"input": "weakpass", "output": "FAIL"},
            ],
            "starter_code": _make_starters(
                '''
pwd = input()
has_len = len(pwd) >= 8
has_upper = any(c.isupper() for c in pwd)
has_lower = any(c.islower() for c in pwd)
has_digit = any(c.isdigit() for c in pwd)
has_spec = any(c in "@#$%!&*" for c in pwd)
no_space = " " not in pwd
print("PASS" if all([has_len, has_upper, has_lower, has_digit, has_spec, no_space]) else "FAIL")
                ''',
                '''
import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String p = sc.hasNextLine() ? sc.nextLine() : "";
        boolean up = false, lo = false, di = false, sp = false, noSp = !p.contains(" ");
        for (char c : p.toCharArray()) {
            if (Character.isUpperCase(c)) up = true;
            else if (Character.isLowerCase(c)) lo = true;
            else if (Character.isDigit(c)) di = true;
            else if ("@#$%!&*".indexOf(c) >= 0) sp = true;
        }
        System.out.println((p.length() >= 8 && up && lo && di && sp && noSp) ? "PASS" : "FAIL");
    }
}
                ''',
                '''
#include <stdio.h>
#include <string.h>
#include <ctype.h>

int main() {
    char p[256];
    if (!fgets(p, sizeof(p), stdin)) return 0;
    size_t len = strlen(p);
    if (len > 0 && p[len - 1] == '\\n') p[--len] = '\\0';
    int up = 0, lo = 0, di = 0, sp = 0, space = 0;
    for (size_t i = 0; i < len; i++) {
        if (isupper((unsigned char)p[i])) up = 1;
        else if (islower((unsigned char)p[i])) lo = 1;
        else if (isdigit((unsigned char)p[i])) di = 1;
        else if (strchr("@#$%!&*", p[i])) sp = 1;
        else if (p[i] == ' ') space = 1;
    }
    printf("%s\\n", (len >= 8 && up && lo && di && sp && !space) ? "PASS" : "FAIL");
    return 0;
}
                ''',
            ),
            "test_cases": [
                {"input": "Portal@2026", "expected": "PASS", "is_sample": True},
                {"input": "weakpass", "expected": "FAIL", "is_sample": True},
                {"input": "NoDigit@A", "expected": "FAIL", "is_sample": False},
                {"input": "Valid#99", "expected": "PASS", "is_sample": False},
                {"input": "Bad Space@1", "expected": "FAIL", "is_sample": False},
            ],
        },
    ],
}


def get_coding_questions_for_domain(domain_id: str) -> list[dict[str, Any]]:
    return DOMAIN_CODING_BANK[domain_id]


def sanitize_coding_questions_for_client(questions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return questions with visible sample test cases only (hidden test cases stay server-side)."""
    sanitized = []
    for q in questions:
        sample_cases = [tc for tc in q["test_cases"] if tc.get("is_sample")]
        sanitized.append({
            "id": q["id"],
            "title": q["title"],
            "difficulty": q["difficulty"],
            "prompt": q["prompt"],
            "input_format": q["input_format"],
            "output_format": q["output_format"],
            "examples": q["examples"],
            "starter_code": q["starter_code"],
            "sample_test_cases": sample_cases,
            "total_test_cases": len(q["test_cases"]),
        })
    return sanitized


def _validate_python_ast(code: str) -> str | None:
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"SyntaxError at line {exc.lineno}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BLOCKED_PYTHON_MODULES:
                    return f"Security restriction: importing '{root_mod}' is not allowed in the sandbox."
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_mod = node.module.split(".")[0]
                if root_mod in BLOCKED_PYTHON_MODULES:
                    return f"Security restriction: importing '{root_mod}' is not allowed in the sandbox."
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_PYTHON_CALLS:
                return f"Security restriction: calling '{node.func.id}()' is not allowed in the sandbox."
    return None


def _run_python_cases(code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
    err = _validate_python_ast(code)
    if err:
        return {
            "language": "python",
            "compiler_unavailable": False,
            "compile_error": err,
            "results": [
                {
                    "case_number": idx + 1,
                    "is_sample": bool(tc.get("is_sample")),
                    "input": tc["input"] if tc.get("is_sample") else "[Hidden Test Case]",
                    "expected": tc["expected"] if tc.get("is_sample") else "[Hidden]",
                    "actual": "",
                    "passed": False,
                    "error": err,
                }
                for idx, tc in enumerate(test_cases)
            ],
        }

    results = []
    with tempfile.TemporaryDirectory(prefix="ai_bot_py_") as tmpdir:
        script_path = Path(tmpdir) / "solution.py"
        script_path.write_text(code, encoding="utf-8")

        safe_env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONNOUSERSITE": "1",
            "PYTHONIOENCODING": "utf-8",
        }

        for idx, tc in enumerate(test_cases):
            is_sample = bool(tc.get("is_sample"))
            try:
                proc = subprocess.run(
                    [sys.executable, "-I", str(script_path)],
                    input=tc["input"] + "\n",
                    capture_output=True,
                    text=True,
                    timeout=3,
                    cwd=tmpdir,
                    env=safe_env,
                )
                actual = proc.stdout.strip()
                stderr = proc.stderr.strip()
                passed = proc.returncode == 0 and actual == tc["expected"].strip()
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": actual if is_sample else ("Matched" if passed else f"Output mismatch ({len(actual)} chars)"),
                    "passed": passed,
                    "error": stderr[:300] if proc.returncode != 0 else "",
                })
            except subprocess.TimeoutExpired:
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": "",
                    "passed": False,
                    "error": "Time Limit Exceeded (3s max)",
                })

    return {"language": "python", "compiler_unavailable": False, "compile_error": None, "results": results}


def _run_java_cases(code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
    javac = shutil.which("javac")
    java = shutil.which("java")
    if not javac or not java:
        return {
            "language": "java",
            "compiler_unavailable": True,
            "compile_error": "Local JDK (javac/java) is not installed on this server. Please use Python for local sandbox evaluation, or install JDK and restart the backend.",
            "results": [],
        }

    for forbidden in ["Runtime.getRuntime", "ProcessBuilder", "java.io.File", "java.net."]:
        if forbidden in code:
            return {
                "language": "java",
                "compiler_unavailable": False,
                "compile_error": f"Security restriction: '{forbidden}' is not allowed in the sandbox.",
                "results": [],
            }

    with tempfile.TemporaryDirectory(prefix="ai_bot_java_") as tmpdir:
        src = Path(tmpdir) / "Main.java"
        src.write_text(code, encoding="utf-8")
        comp = subprocess.run([javac, str(src)], capture_output=True, text=True, timeout=10, cwd=tmpdir)
        if comp.returncode != 0:
            return {
                "language": "java",
                "compiler_unavailable": False,
                "compile_error": comp.stderr.strip()[:500],
                "results": [],
            }

        results = []
        for idx, tc in enumerate(test_cases):
            is_sample = bool(tc.get("is_sample"))
            try:
                proc = subprocess.run(
                    [java, "-Xmx128m", "-cp", tmpdir, "Main"],
                    input=tc["input"] + "\n",
                    capture_output=True,
                    text=True,
                    timeout=3,
                    cwd=tmpdir,
                )
                actual = proc.stdout.strip()
                passed = proc.returncode == 0 and actual == tc["expected"].strip()
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": actual if is_sample else ("Matched" if passed else "Output mismatch"),
                    "passed": passed,
                    "error": proc.stderr.strip()[:300] if proc.returncode != 0 else "",
                })
            except subprocess.TimeoutExpired:
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": "",
                    "passed": False,
                    "error": "Time Limit Exceeded (3s max)",
                })
        return {"language": "java", "compiler_unavailable": False, "compile_error": None, "results": results}


def _run_c_cases(code: str, test_cases: list[dict[str, Any]]) -> dict[str, Any]:
    gcc = shutil.which("gcc")
    if not gcc:
        return {
            "language": "c",
            "compiler_unavailable": True,
            "compile_error": "Local C compiler (gcc) is not installed on this server. Please use Python for local sandbox evaluation, or install GCC and restart the backend.",
            "results": [],
        }

    for forbidden in ["system(", "popen(", "fork(", "exec"]:
        if re.search(rf"\b{re.escape(forbidden.rstrip('('))}\s*\(", code):
            return {
                "language": "c",
                "compiler_unavailable": False,
                "compile_error": f"Security restriction: '{forbidden}' is not allowed in the sandbox.",
                "results": [],
            }

    with tempfile.TemporaryDirectory(prefix="ai_bot_c_") as tmpdir:
        src = Path(tmpdir) / "main.c"
        exe = Path(tmpdir) / ("main.exe" if os.name == "nt" else "main")
        src.write_text(code, encoding="utf-8")
        comp = subprocess.run([gcc, str(src), "-O2", "-lm", "-o", str(exe)], capture_output=True, text=True, timeout=10, cwd=tmpdir)
        if comp.returncode != 0:
            return {
                "language": "c",
                "compiler_unavailable": False,
                "compile_error": comp.stderr.strip()[:500],
                "results": [],
            }

        results = []
        for idx, tc in enumerate(test_cases):
            is_sample = bool(tc.get("is_sample"))
            try:
                proc = subprocess.run(
                    [str(exe)],
                    input=tc["input"] + "\n",
                    capture_output=True,
                    text=True,
                    timeout=3,
                    cwd=tmpdir,
                )
                actual = proc.stdout.strip()
                passed = proc.returncode == 0 and actual == tc["expected"].strip()
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": actual if is_sample else ("Matched" if passed else "Output mismatch"),
                    "passed": passed,
                    "error": proc.stderr.strip()[:300] if proc.returncode != 0 else "",
                })
            except subprocess.TimeoutExpired:
                results.append({
                    "case_number": idx + 1,
                    "is_sample": is_sample,
                    "input": tc["input"] if is_sample else "[Hidden Test Case]",
                    "expected": tc["expected"] if is_sample else "[Hidden]",
                    "actual": "",
                    "passed": False,
                    "error": "Time Limit Exceeded (3s max)",
                })
        return {"language": "c", "compiler_unavailable": False, "compile_error": None, "results": results}


def evaluate_code_for_question(question: dict[str, Any], language: str, code: str, sample_only: bool = False) -> dict[str, Any]:
    lang = language.lower().strip()
    cases = [tc for tc in question["test_cases"] if tc.get("is_sample")] if sample_only else question["test_cases"]

    if lang == "python":
        exec_res = _run_python_cases(code, cases)
    elif lang == "java":
        exec_res = _run_java_cases(code, cases)
    elif lang == "c":
        exec_res = _run_c_cases(code, cases)
    else:
        return {
            "language": lang,
            "compiler_unavailable": False,
            "compile_error": f"Unsupported language: {language}",
            "results": [],
            "passed_count": 0,
            "total_count": len(cases),
            "score": 0.0,
        }

    results = exec_res["results"]
    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(cases)
    score = round((passed_count / total_count) * 100.0, 1) if total_count > 0 else 0.0
    exec_res["passed_count"] = passed_count
    exec_res["total_count"] = total_count
    exec_res["score"] = score
    return exec_res
