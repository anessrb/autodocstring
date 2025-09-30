from typing import List, Dict, Any


def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("n must be >= 0")
    return 1 if n == 0 else n * factorial(n - 1)


def is_prime(num: int) -> bool:
    if num < 2:
        return False
    for i in range(2, int(num**0.5) + 1):
        if num % i == 0:
            return False
    return True


def fibonacci(n: int) -> List[int]:
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def reverse_string(s: str) -> str:
    return s[::-1]


def count_words(text: str) -> Dict[str, int]:
    words = text.lower().split()
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts


def merge_dicts(d1: Dict[str, Any], d2: Dict[str, Any]) -> Dict[str, Any]:
    merged = d1.copy()
    merged.update(d2)
    return merged


def unique_items(seq: List[Any]) -> List[Any]:
    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def average12(values: List[float]) -> float:
    if not values:
        raise ValueError("values cannot be empty")
    return sum(values) / len(values)


def flatten_list1(nested: List[List[Any]]) -> List[Any]:
    return [item for sublist in nested for item in sublist]


def greet_user(name: str, age: int = None) -> str:
    if age is not None:
        return f"Hello, {name}! You are {age} years old."
    return f"Hello, {name}!"
