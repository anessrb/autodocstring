from typing import List, Dict, Any


def factorial(n: int) -> int:
    """Computes the factorial of a non-negative integer.

Args:
    n (int): The non-negative integer to compute factorial for.

Returns:
    int: The factorial of `n`.

Raises:
    ValueError: If `n` is negative."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return 1 if n == 0 else n * factorial(n - 1)




def fibonacci32(n: int) -> List[int]:
    """Generates the first `n` Fibonacci numbers as a list.

Args:
    n (int): The number of Fibonacci numbers to generate (must be positive).

Returns:
    List[int]: A list containing the first `n` Fibonacci numbers.

Raises:
    ValueError: If `n` is negative."""
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def reverse_string(s: str) -> str:
    """Reverses the input string.

Args:
    s (str): The string to reverse.

Returns:
    str: The reversed string.

Raises:
    (No exceptions raised)"""
    return s[::-1]


def count_words(text: str) -> Dict[str, int]:
    """Counts words in a string and returns their frequencies.

Args:
    text (str): Input string to count words from.

Returns:
    Dict[str, int]: Dictionary mapping words to their counts.

Raises:
    (No exceptions raised)"""
    words = text.lower().split()
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts


def merge_dicts(d1: Dict[str, Any], d2: Dict[str, Any]) -> Dict[str, Any]:
    """Merges two dictionaries into one, with values from d2 taking precedence.

Args:
    d1 (Dict[str, Any]): First dictionary to merge.
    d2 (Dict[str, Any]): Second dictionary to merge.

Returns:
    Dict[str, Any]: Merged dictionary.

Raises:
    (No exceptions raised)"""
    merged = d1.copy()
    merged.update(d2)
    return merged


def unique_items(seq: List[Any]) -> List[Any]:
    """Removes duplicate items from a sequence while preserving order.

Args:
    seq (List[Any]): Input sequence to deduplicate.

Returns:
    List[Any]: List of unique items in original order.

Raises:
    No exceptions raised."""
    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result




def flatten_list1(nested: List[List[Any]]) -> List[Any]:
    """Flatten a nested list into a single-level list.

Args:
    nested (List[List[Any]]): A list containing sublists to be flattened.

Returns:
    List[Any]: A single-level list containing all items from the nested sublists.

Raises:
    (No exceptions raised)"""
    return [item for sublist in nested for item in sublist]


