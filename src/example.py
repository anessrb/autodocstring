from typing import List, Dict, Any


def factorial(n: int) -> int:
    """Compute the factorial of a non-negative integer."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return 1 if n == 0 else n * factorial(n - 1)


def is_prime(num: int) -> bool:
    """Check if a number is prime."""
    if num < 2:
        return False
    for i in range(2, int(num**0.5) + 1):
        if num % i == 0:
            return False
    return True


def fibonacci(n: int) -> List[int]:
    """Generate the first n Fibonacci numbers."""
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def reverse_string(s: str) -> str:
    """Return the reverse of the input string."""
    return s[::-1]


def count_words(text: str) -> Dict[str, int]:
    """Count word frequencies in a text string."""
    words = text.lower().split()
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts


def merge_dicts(d1: Dict[str, Any], d2: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two dictionaries. Values from d2 override d1."""
    merged = d1.copy()
    merged.update(d2)
    return merged


def unique_items(seq: List[Any]) -> List[Any]:
    """Return a list of unique items preserving order."""
    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def average(values: List[float]) -> float:
    """Compute the average of a list of numbers."""
    if not values:
        raise ValueError("values cannot be empty")
    return sum(values) / len(values)


def flatten_list(nested: List[List[Any]]) -> List[Any]:
    """Flatten a list of lists into a single list."""
    return [item for sublist in nested for item in sublist]


def greet_user(name: str, age: int = None) -> str:
    """Return a greeting message for a user."""
    if age is not None:
        return f"Hello, {name}! You are {age} years old."
    return f"Hello, {name}!"
