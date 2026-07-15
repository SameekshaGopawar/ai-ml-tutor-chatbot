---
subject: "Python"
module: "Python Fundamentals"
topic: "Type Conversion & Casting"
slug: "type_conversion_and_casting"
difficulty: "Beginner"
estimated_time_minutes: 15
prerequisites: ["variables_and_data_types"]
related_topics: ["operators_and_expressions", "input_output_operations"]
tags: ["python", "fundamentals", "type-conversion"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Type Conversion & Casting

## Learning Objectives
- Understand the difference between implicit and explicit type conversion.
- Use `int()`, `float()`, `str()`, and `bool()` to convert between types.
- Recognize when a conversion will fail and raise an error.

## Definition
Type conversion (also called casting) is the process of converting a value from one data type to another, either automatically by Python (implicit) or manually by the programmer using built-in functions (explicit).

## Intuition
Imagine you have a number written on a sticky note, but you need it as spoken words to read aloud, or vice versa — the underlying value is the same, but the "container" or format it's held in changes. Type conversion does exactly that with data: same information, different type.

## Theory
Python performs **implicit conversion** automatically in some situations, such as when adding an `int` and a `float` (the result becomes a `float`). **Explicit conversion** requires calling a built-in function like `int()`, `float()`, `str()`, or `bool()` to force a value into a specific type. Not all conversions are valid — for example, converting the string `"hello"` to an `int` raises a `ValueError`, since there's no numeric meaning behind that text.

## Mathematical Explanation
Not directly mathematical, though numeric conversions follow expected rules: converting a float to an int truncates the decimal part (does not round), e.g. `int(9.9)` equals `9`, not `10`.

## Syntax
```python
int(value)
float(value)
str(value)
bool(value)
```

## Code Examples
```python
x = "10"
y = int(x) + 5
print(y)  # 15

price = 19.99
print(str(price) + " dollars")  # "19.99 dollars"

print(int(9.9))     # 9 (truncated, not rounded)
print(bool(0))       # False
print(bool(""))      # False
print(bool("hello")) # True
```

## Worked Example
```python
user_input = "25"          # input() always returns a string
age = int(user_input)      # explicit conversion to int
next_year_age = age + 1
print(f"Next year you'll be {next_year_age}")  # Next year you'll be 26
```
Without the explicit `int()` conversion, `age + 1` would fail with a `TypeError`, since you can't add an integer to a string directly.

## Visual/Conceptual Explanation
[Placeholder: arrows showing conversion paths between int, float, str, and bool, with an X marking invalid conversions like `int("hello")`.]

## Real-World Applications
- Converting user input (always a string from `input()`) into numbers for calculations.
- Formatting numeric results as strings for display or file output.
- Cleaning and converting raw data types when reading from CSV/JSON files, where everything may initially be read as strings.

## Advantages
- Gives explicit control over data types, avoiding ambiguity in mixed-type operations.
- Makes intent clear in code — `int(x)` clearly signals "I expect this to become a whole number."

## Limitations
- Conversions can fail at runtime with invalid input (e.g., `int("abc")`), requiring error handling.
- Implicit conversions, while convenient, can sometimes mask bugs if a variable ends up an unexpected type.

## Common Mistakes
- Forgetting that `input()` always returns a string, and trying to do arithmetic on it directly without converting first.
- Assuming `int()` rounds a float, when it actually truncates toward zero.
- Not handling the `ValueError` that occurs when converting a non-numeric string to a number.

## Best Practices
- Always convert user input to the expected type before using it in calculations.
- Wrap conversions in a `try/except` block when the input source isn't guaranteed to be valid.
- Use `round()` explicitly if you want rounding behavior instead of relying on `int()`'s truncation.

## Interview Questions
1. What is the difference between implicit and explicit type conversion?
2. What happens when you call `int("3.5")` directly? Why?
3. Does `int(4.9)` round or truncate? What is the result?

## Practice Problems
1. Write a program that takes two numbers as string input, converts them, and prints their sum.
2. Predict and verify the output of `int(3.99)`, `round(3.99)`, and `float("3")`.
3. Write a function that safely converts a string to an int, returning `None` if the conversion fails.

## Quiz (MCQs)
1. What does `int("3.5")` do?
   a) Returns 3  b) Returns 4  c) Raises a ValueError  d) Returns 3.5
   **Answer: c) Raises a ValueError**
2. What does `int(7.8)` return?
   a) 8  b) 7  c) 7.8  d) Error
   **Answer: b) 7**
3. What type does `input()` always return?
   a) int  b) float  c) str  d) bool
   **Answer: c) str**

## Summary
Type conversion changes a value from one data type to another, either implicitly by Python or explicitly using functions like `int()`, `str()`, `float()`, and `bool()`. Explicit conversion is especially important when working with user input, which is always received as a string.

## Related Topics
- Variables & Data Types
- Operators & Expressions
- Input/Output Operations

## Further Reading
- Python official documentation, built-in functions reference (`int`, `float`, `str`, `bool`).
