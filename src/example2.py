from typing import List, Dict, Any



def unique_items(seq: List[Any]) -> List[Any]:
    """Removes duplicate items from a sequence while preserving order.

Args:
    seq (List[Any]): Input sequence to process.

Returns:
    List[Any]: List containing only the first occurrence of each item.

Raises:
    None."""
    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result




def flatten_list12(nested: List[List[Any]]) -> List[Any]:
    """Flatten a nested list of lists into a single list.

Args:
    nested (List[List[Any]]): A list containing sublists to be flattened.

Returns:
    List[Any]: A single flattened list containing all items from the sublists.

Raises:
    (No exceptions raised)"""
    return [item for sublist in nested for item in sublist]


