---
subject: "Python"
module: "Control Flow"
topic: "Conditional Statements"
slug: "conditional_statements"
difficulty: "Beginner"
estimated_time_minutes: 20
prerequisites: ["operators_and_expressions"]
related_topics: ["loops_for_and_while", "operators_and_expressions"]
tags: ["python", "control-flow", "conditionals"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Conditional Statements

## Learning Objectives
- Use `if`, `elif`, and `else` to control which code runs based on conditions.
- Write nested conditionals.
- Use ternary (conditional) expressions for simple one-line conditionals.

## Definition
A conditional statement lets a program execute different blocks of code depending on whether a specified condition evaluates to `True` or `False`.

## Intuition
Conditionals are the "if this, then that" logic of programming — like deciding "if it's raining, take an umbrella; otherwise, don't." The program checks a condition and follows one path or another based on the result.

## Theory
Python's `if` statement evaluates a boolean expression; if `True`, the indented block underneath runs. An optional `elif` (else-if) checks additional conditions in order if the previous ones were `False`, and an optional final `else` runs if none of the prior conditions were true. Only the first matching branch executes — Python does not check further conditions once one is satisfied.

## Mathematical Explanation
Conditionals rely on boolean logic (True/False values) produced by comparison and logical operators, following standard logical rules (AND, OR, NOT).

## Syntax
```python
if condition1:
    # runs if condition1 is True
elif condition2:
    # runs if condition1 is False and condition2 is True
else:
    # runs if none of the above are True
```

## Code Examples
```python
age = 20

if age < 13:
    print("Child")
elif age < 20:
    print("Teenager")
else:
    print("Adult")
# Output: Adult

# Ternary expression
status = "Adult" if age >= 18 else "Minor"
print(status)  # Adult
```

## Worked Example
```python
score = 85

if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
else:
    grade = "F"

print(grade)  # B
```
Python checks each condition top to bottom; since 85 is not >= 90 but is >= 80, it assigns "B" and skips the remaining checks entirely.

## Visual/Conceptual Explanation
[Placeholder: a flowchart with a diamond decision shape for each condition, branching into different output boxes, converging at the end.]

## Real-World Applications
- Validating user input before processing it.
- Implementing business rules (e.g., pricing tiers, eligibility checks).
- Controlling program flow in almost every non-trivial script.

## Advantages
- Simple, readable way to express decision-making logic.
- `elif` chains avoid deeply nested `if` statements for sequential checks.

## Limitations
- Deeply nested conditionals can become hard to read; consider restructuring with functions or early returns.
- Ternary expressions should be used only for simple conditions — complex logic in a ternary hurts readability.

## Common Mistakes
- Using `=` instead of `==` inside a condition, which is a syntax error in Python (unlike some other languages where it can silently cause bugs).
- Writing redundant conditions, e.g. checking `if x == True` instead of simply `if x`.
- Forgetting that only the first matching `elif` branch runs, not all conditions that happen to be true.

## Best Practices
- Order `elif` conditions from most specific to most general (or vice versa, depending on the logic) to avoid unreachable branches.
- Use early returns in functions to reduce nested `if/else` depth.
- Keep conditions simple and readable; break complex boolean expressions into well-named variables.

## Interview Questions
1. What is the difference between `if/elif/else` and multiple separate `if` statements?
2. How does Python's ternary (conditional) expression syntax work?
3. Why might deeply nested conditionals be considered bad practice?

## Practice Problems
1. Write a program that categorizes a number as positive, negative, or zero.
2. Write a program that determines if a year is a leap year using nested conditionals.
3. Rewrite a set of nested `if/else` statements using `elif` to flatten the structure.

## Quiz (MCQs)
1. What happens if none of the `if`/`elif` conditions are True and there's no `else`?
   a) An error occurs  b) The first block runs anyway  c) Nothing happens, execution continues after the block  d) The program crashes
   **Answer: c) Nothing happens, execution continues after the block**
2. In `if score >= 80: grade = "B"` followed by more `elif`s, what happens once a matching branch is found?
   a) All matching branches execute  b) Only the first matching branch executes, then the rest are skipped  c) The program restarts the check  d) It causes an error
   **Answer: b) Only the first matching branch executes, then the rest are skipped**
3. What is `"Adult" if age >= 18 else "Minor"` an example of?
   a) A loop  b) A ternary (conditional) expression  c) A function  d) A dictionary
   **Answer: b) A ternary (conditional) expression**

## Summary
Conditional statements (`if`, `elif`, `else`) let a program branch its execution based on boolean conditions, evaluated top to bottom until the first match. Ternary expressions offer a compact one-line alternative for simple conditions.

## Related Topics
- Operators & Expressions
- Loops (for & while)
- Loop Control Statements

## Further Reading
- Python official documentation, "if Statements" section of the tutorial.
