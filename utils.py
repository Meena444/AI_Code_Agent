# ai_coding_agent/utils.py
import logging

def setup_logging():
    """Setup basic logging configuration."""
    logging.basicConfig(level=logging.INFO)

def is_palindrome(s: str) -> bool:
    """Check if a string is a palindrome."""
    return s == s[::-1]

def factorial(n: int) -> int:
    """Calculate factorial of a number using recursion."""
    if n == 0:
        return 1
    return n * factorial(n - 1)

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero!")
    return a / b

def square(a):
    return a ** 2

def modulo(a, b):
    if b == 0:
        raise ValueError("Cannot perform modulo operation by zero!")
    return a % b