---
subject: "Python"
module: "Python Fundamentals"
topic: "Operators & Expressions"
slug: "operators_and_expressions"
difficulty: "Beginner"
estimated_time_minutes: 20
prerequisites: ["variables_and_data_types"]
related_topics: ["conditional_statements", "type_conversion_and_casting"]
tags: ["python", "fundamentals", "operators"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Operators & Expressions

## Learning Objectives
- Identify Python's arithmetic, comparison, logical, and bitwise operators.
- Understand operator precedence and how expressions are evaluated.
- Combine operators to build more complex expressions.

## Definition
An operator is a symbol that performs an operation on one or more values (called operands), and an expression is any combination of values and operators that Python evaluates to produce a result.

## Intuition
Operators are like the verbs of a programming sentence — `+`, `-`, `==`, `and` — each tells Python to do something specific with the values around it. An expression is the full "sentence" that Python reads and reduces down to a single value.

## Theory
Python groups operators into several categories: arithmetic (`+`, `-`, `*`, `/`, `//`, `%`, `**`), comparison (`==`, `!=`, `<`, `>`, `<=`, `>=`), logical (`and`, `or`, `not`), and bitwise (`&`, `|`, `^`, `~`, `<<`, `>>`). When an expression contains multiple operators, Python evaluates them according to a defined precedence order (similar to standard math's order of operations), unless parentheses override that order.

## Mathematical Explanation
Arithmetic operators follow standard mathematical rules, with `**` representing exponentiation, `//` representing floor (integer) division, and `%` representing the modulo (remainder) operation. Precedence generally follows: parentheses, exponentiation, multiplication/division, addition/subtraction, comparisons, and logical operators last.

## Syntax
```python
result = operand1 operator operand2
```

## Code Examples
```python
print(7 // 2)   # 3   (floor division)
print(7 % 2)    # 1   (remainder)
print(2 ** 3)   # 8   (exponentiation)

print(5 > 3 and 2 < 4)   # True
print(not True)          # False

print((3 + 2) * 4)       # 20, parentheses evaluated first
```

## Worked Example
Evaluate `3 + 4 * 2 > 10 and not False`:
```
Step 1: 4 * 2 = 8            (multiplication before addition)
Step 2: 3 + 8 = 11           (addition)
Step 3: 11 > 10 -> True      (comparison)
Step 4: not False -> True    (logical not)
Step 5: True and True -> True
```

## Visual/Conceptual Explanation
[Placeholder: a precedence pyramid showing parentheses at the top, then exponentiation, then multiplication/division, then addition/subtraction, then comparisons, then logical operators at the bottom.]

## Real-World Applications
- Writing conditions for `if` statements and loops.
- Performing calculations in data processing and financial applications.
- Building boolean filters for data analysis (e.g., filtering rows in a DataFrame).

## Advantages
- Rich, expressive set of operators reduces the need for verbose function calls for simple operations.
- Operator precedence mirrors familiar mathematical conventions, making expressions intuitive to read.

## Limitations
- Complex expressions with many chained operators can become hard to read without parentheses for clarity.
- Some operators behave differently on different types (e.g., `+` concatenates strings but adds numbers), which can confuse beginners.

## Common Mistakes
- Confusing `/` (true division, always returns a float) with `//` (floor division, returns an integer for integer inputs).
- Forgetting operator precedence and getting unexpected results, e.g. assuming `3 + 4 * 2` equals `14` instead of `11`.
- Using `=` instead of `==` when trying to compare two values.

## Best Practices
- Use parentheses liberally to make precedence explicit, even when not strictly required, for readability.
- Avoid overly long chained expressions — break them into intermediate variables with descriptive names.

## Interview Questions
1. What is the difference between `/` and `//` in Python?
2. What does the `%` operator compute?
3. What is operator precedence, and how can you override it?

## Practice Problems
1. Without running code, predict the result of `10 - 2 * 3 + 1`.
2. Write an expression that checks if a number is both greater than 0 and even.
3. Compute `2 ** 3 ** 2` and explain the order of evaluation (hint: exponentiation is right-associative).

## Quiz (MCQs)
1. What does `17 // 5` evaluate to?
   a) 3.4  b) 3  c) 2  d) 3.0
   **Answer: b) 3**
2. What is the result of `10 % 3`?
   a) 3  b) 3.33  c) 1  d) 0
   **Answer: c) 1**
3. Which operator has the highest precedence?
   a) Addition  b) Comparison  c) Parentheses  d) Logical AND
   **Answer: c) Parentheses**

## Summary
Operators combine values into expressions that Python evaluates according to a defined precedence order. Understanding arithmetic, comparison, logical, and bitwise operators — and how they interact — is essential for writing correct conditions and calculations.

## Related Topics
- Conditional Statements
- Type Conversion & Casting
- Variables & Data Types

## Further Reading
- Python official documentation, "Operator Precedence" table in the language reference.
