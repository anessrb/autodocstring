def fibonacci(n):
    """Generates the first `n` numbers in the Fibonacci sequence.

Args:
    n (int): Number of Fibonacci numbers to generate.

Returns:
    list[int]: List containing the first `n` Fibonacci numbers.

Raises:
    (No exceptions raised)."""
    a, b = 0, 1
    sequence = []
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence
