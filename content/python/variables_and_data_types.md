---
subject: "Python"
module: "Python Fundamentals"
topic: "Variables & Data Types"
slug: "variables_and_data_types"
difficulty: "Beginner"
estimated_time_minutes: 20
prerequisites: []
related_topics: ["type_conversion_and_casting", "operators_and_expressions"]
tags: ["python", "fundamentals", "variables", "data-types"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Variables & Data Types

## Learning Objectives
- Understand what a variable is and how Python assigns values to names.
- Identify Python's core built-in data types.
- Use `type()` to check the type of a value.

## Definition
A variable is a name that refers to a value stored in memory. A data type describes what kind of value a variable holds (e.g., a whole number, text, or a true/false value), which determines what operations can be performed on it.

## Intuition
Think of a variable as a labeled box. The label (variable name) doesn't change, but you can put different things (values) inside the box over time. The "type" is what kind of item is currently inside — a number, a word, a list of items, etc.

## Theory
In Python, variables are created the moment you first assign a value to them — there's no separate declaration step like in some other languages. Python is dynamically typed, meaning a variable's type is determined by the value it currently holds, and can change if reassigned. Core built-in types include `int` (whole numbers), `float` (decimal numbers), `str` (text), `bool` (True/False), and `NoneType` (representing "no value").

## Mathematical Explanation
Not directly applicable — this is a language/type-system concept rather than a mathematical one, though numeric types (`int`, `float`) follow standard arithmetic rules.

## Syntax
```python
variable_name = value
```

## Code Examples
```python
age = 21              # int
price = 19.99          # float
name = "Sameeksha"      # str
is_student = True       # bool
nothing = None          # NoneType

print(type(age))        # <class 'int'>
print(type(price))      # <class 'float'>
```

## Worked Example
```python
x = 5          # x is an int
print(type(x)) # <class 'int'>

x = "hello"    # x is reassigned to a str
print(type(x)) # <class 'str'>
```
This shows dynamic typing in action: the same variable name `x` can point to different types over its lifetime, because the type belongs to the value, not the variable name itself.

## Visual/Conceptual Explanation
[Placeholder: diagram of labeled boxes ("age", "name", "is_student") each containing a different type of value, illustrating variables as named containers.]

## Real-World Applications
- Storing user input, configuration values, and computed results throughout any Python program.
- Representing structured data before passing it into functions, APIs, or ML models.

## Advantages
- Dynamic typing makes Python quick to write and flexible for prototyping.
- Clear built-in types cover most common data needs without extra libraries.

## Limitations
- Dynamic typing can hide type-related bugs until runtime, since there's no compile-time type checking by default.
- Implicit type flexibility can sometimes lead to subtle errors when a variable's type changes unexpectedly.

## Common Mistakes
- Assuming a variable's type never changes, then getting a `TypeError` from an operation Ilike adding a string and a number.
- Confusing `=` (assignment) with `==` (equality comparison).
- Not checking a variable's type before performing type-specific operations on data of uncertain origin (e.g., from user input).

## Best Practices
- Use descriptive variable names that reflect what the value represents.
- Use type hints (`age: int = 21`) in larger projects for clarity and tooling support, even though Python doesn't enforce them at runtime.
- Check types explicitly with `isinstance()` when correctness depends on it, rather than assuming.

## Interview Questions
1. Is Python statically or dynamically typed? What does that mean?
2. What are Python's core built-in data types?
3. What does `type()` return, and how is it different from `isinstance()`?

## Practice Problems
1. Write code that stores your name, age, and whether you're a student, and print the type of each.
2. Write a function that takes a variable and returns a string describing its type in plain English.
3. Predict the output type at each step: `x = 5`, `x = x / 2`, `x = str(x)`.

## Quiz (MCQs)
1. What will `type(3.0)` return?
   a) int  b) float  c) str  d) bool
   **Answer: b) float**
2. Python variables are:
   a) Statically typed  b) Dynamically typed  c) Not typed at all  d) Typed only in classes
   **Answer: b) Dynamically typed**
3. What does `None` represent?
   a) Zero  b) An empty string  c) The absence of a value  d) False
   **Answer: c) The absence of a value**

## Summary
Variables in Python are names bound to values, and their type is determined dynamically by whatever value they currently hold. Understanding the core built-in types (`int`, `float`, `str`, `bool`, `NoneType`) is the foundation for everything else in the language.

## Related Topics
- Type Conversion & Casting
- Operators & Expressions
- Input/Output Operations

## Further Reading
- Python official documentation: "An Informal Introduction to Python" (data types section).
