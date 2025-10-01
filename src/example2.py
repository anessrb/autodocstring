from typing import List, Dict, Any



def unique_items(seq: List[Any]) -> List[Any]:
    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result




def flatten_list12(nested: List[List[Any]]) -> List[Any]:
    return [item for sublist in nested for item in sublist]


