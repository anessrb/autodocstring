def calculate_statistics(numbers, round_result=False, exclude_negatives=False):
    if not numbers:
        return None

    if exclude_negatives:
        numbers = [n for n in numbers if n >= 0]

    total = sum(numbers)
    count = len(numbers)
    mean = total / count if count > 0 else 0
    minimum = min(numbers) if count > 0 else None
    maximum = max(numbers) if count > 0 else None

    if round_result:
        mean = round(mean, 2)

    return {
        "count": count,
        "sum": total,
        "mean": mean,
        "min": minimum,
        "max": maximum
    }
