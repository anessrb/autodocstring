def mehdi():
    """Short one-line summary.

Returns:
    Optional[str]: Returns None if x is "1", "a" if x is "2", or "b" if x is "3"."""
    x="a"
    if x =="1": return None
    if x =="2": return "a"
    if x =="3": return "b"

from typing import List, Dict, Any

def unique_items(seq: List[Any]) -> List[Any]:

    """Removes duplicate items from a sequence while preserving order.

Args:
    seq (List[Any]): Input sequence to process.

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
