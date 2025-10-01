def mehdi():
    x="a"
    if x =="1": return None
    if x =="2": return "a"
    if x =="3": return "b"

from typing import List, Dict, Any

def unique_items(seq: List[Any]) -> List[Any]:

    seen = set()
    result = []
    for item in seq:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
