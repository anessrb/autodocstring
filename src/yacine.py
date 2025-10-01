def calculate_statistics(numbers, round_result=False, exclude_negatives=False):
    """Calculates basic statistics for a list of numbers.

Args:
    numbers (list[float]): List of numbers to analyze.
    round_result (bool, optional): Whether to round the mean to 2 decimal places. Defaults to False.
    exclude_negatives (bool, optional): Whether to exclude negative numbers from calculations. Defaults to False.

Returns:
    dict: Dictionary containing statistics with keys: "count", "sum", "mean", "min", "max".
          Returns None if input list is empty.

Raises:
    (No exceptions raised)"""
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
