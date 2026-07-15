---
subject: "Python"
module: "Advanced Python"
topic: "Comprehensions"
slug: "list_comprehensions"
difficulty: "Beginner"
estimated_time_minutes: 20
prerequisites: ["lists", "loops_for_and_while"]
related_topics: ["lists", "iterators_and_generators", "lambda_functions"]
tags: ["python", "lists", "comprehensions"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# List Comprehensions

## Learning Objectives
- Understand what a list comprehension is and how it differs from a regular `for` loop.
- Be able to write list comprehensions with conditions (filtering).
- Recognize when a comprehension improves readability versus when it hurts it.

## Definition
A list comprehension is a concise way to create a new list by applying an expression to each item in an existing iterable, optionally filtering which items are included, all in a single line.

## Intuition
Instead of writing several lines to build a list step by step with a loop and `.append()`, a list comprehension lets you describe the list the way you might say it in English: "give me x squared, for every x in this range."

## Theory
A list comprehension has the general shape `[expression for item in iterable if condition]`. Python evaluates the `expression` for each `item` in the `iterable` that satisfies the optional `condition`, collecting the results into a new list. It is internally similar to a `for` loop that builds a list, but expressed as a single expression.

## Mathematical Explanation
List comprehensions closely mirror mathematical set-builder notation, e.g. {x² : x ∈ ℕ, x < 10} corresponds almost directly to `[x**2 for x in range(10)]`.

## Syntax
```python
[expression for item in iterable]
[expression for item in iterable if condition]
```

## Code Examples
```python
squares = [x**2 for x in range(5)]
print(squares)  # [0, 1, 4, 9, 16]

evens = [x for x in range(10) if x % 2 == 0]
print(evens)  # [0, 2, 4, 6, 8]

words = ["hello", "world"]
upper_words = [w.upper() for w in words]
print(upper_words)  # ['HELLO', 'WORLD']
```

## Worked Example
Suppose you have a list of temperatures in Celsius and want only the ones above freezing, converted to Fahrenheit:
```python
celsius_temps = [-5, 0, 15, 20, -2, 30]

above_freezing_fahrenheit = [
    (c * 9/5) + 32
    for c in celsius_temps
    if c > 0
]
print(above_freezing_fahrenheit)  # [59.0, 68.0, 86.0]
```
The comprehension both filters (`if c > 0`) and transforms (`(c * 9/5) + 32`) in one line.

## Visual/Conceptual Explanation
[Placeholder: diagram showing an arrow flowing from an input list through a "filter" gate and then a "transform" box, producing the output list.]

## Real-World Applications
- Cleaning and transforming raw data before analysis (e.g., extracting one field from a list of dictionaries).
- Quickly building lookup lists or filtered subsets of data in data science workflows.
- Flattening nested lists.

## Advantages
- More concise and often more readable than an equivalent multi-line loop.
- Can be marginally faster than an explicit loop with `.append()` due to internal optimizations.

## Limitations
- Overly complex comprehensions (multiple nested loops or conditions) can become hard to read — sometimes a regular loop is clearer.
- Not ideal when the loop body has side effects unrelated to building a list (e.g., printing or logging).

## Common Mistakes
- Writing a comprehension so dense with logic that it becomes harder to understand than a plain loop.
- Forgetting that the `if` clause in a comprehension is a filter, not an if/else expression (that requires a different syntax: `[a if condition else b for x in iterable]`).
- Confusing list comprehensions with generator expressions (which use parentheses instead of brackets and are evaluated lazily).

## Best Practices
- Keep comprehensions to one clear transformation and one filter condition; if it needs more, use a regular loop.
- Use meaningful variable names, even in short comprehensions.
- Prefer generator expressions (`(x for x in ...)`) over list comprehensions when you don't need to store the whole list in memory at once.

## Interview Questions
1. What is the difference between a list comprehension and a generator expression?
2. How would you write a list comprehension with both an `if` filter and an `if/else` transformation?
3. Are list comprehensions always faster than a `for` loop with `.append()`?

## Practice Problems
1. Write a list comprehension that returns the squares of only the odd numbers from 1 to 20.
2. Write a list comprehension that extracts the first letter of each word in a list of strings.
3. Write a nested list comprehension that flattens a list of lists into a single list.

## Quiz (MCQs)
1. What does `[x for x in range(5) if x % 2 == 0]` produce?
   a) [0, 1, 2, 3, 4]  b) [0, 2, 4]  c) [1, 3]  d) []
   **Answer: b) [0, 2, 4]**
2. Which bracket type is used for a generator expression instead of a list comprehension?
   a) Square brackets  b) Curly braces  c) Parentheses  d) Angle brackets
   **Answer: c) Parentheses**
3. List comprehensions are best suited for:
   a) Complex multi-step logic with side effects  b) Simple, single-expression transformations of an iterable  c) File I/O operations  d) Defining classes
   **Answer: b) Simple, single-expression transformations of an iterable**

## Summary
List comprehensions provide a concise, expressive syntax for building a new list from an existing iterable, optionally filtering and transforming elements in the process. They improve readability for simple transformations but should be avoided when logic becomes too complex.

## Related Topics
- Lists
- Iterators & Generators
- Lambda Functions
- Dictionary & Set Comprehensions

## Further Reading
- Python official tutorial, "List Comprehensions" section.
- PEP 202, which introduced list comprehensions to Python.
