---
subject: "Python"
module: "Control Flow"
topic: "Loops (for & while)"
slug: "loops_for_and_while"
difficulty: "Beginner"
estimated_time_minutes: 25
prerequisites: ["conditional_statements"]
related_topics: ["loop_control_statements", "lists", "iterators_and_generators"]
tags: ["python", "control-flow", "loops"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Loops (for & while)

## Learning Objectives
- Use `for` loops to iterate over sequences.
- Use `while` loops to repeat code based on a condition.
- Understand `range()` and how it's commonly used with `for` loops.

## Definition
A loop is a control structure that repeats a block of code multiple times, either for each item in a sequence (`for` loop) or as long as a condition remains true (`while` loop).

## Intuition
A `for` loop is like going through a checklist item by item until you reach the end. A `while` loop is like continuing to do something "as long as" a certain condition holds — like eating popcorn while the movie is still playing.

## Theory
A `for` loop iterates directly over the elements of an iterable (a list, string, range, etc.), running the loop body once per element without needing to manually track a counter. A `while` loop instead repeatedly checks a boolean condition before each iteration, running the loop body only if the condition is currently `True`, and stopping as soon as it becomes `False`. `while` loops require the programmer to ensure the condition eventually becomes false, or the loop runs forever (an infinite loop).

## Mathematical Explanation
Not directly mathematical, though loop iteration counts often relate to sequence length or a mathematically defined stopping condition (e.g., "while x > 1").

## Syntax
```python
for item in iterable:
    # loop body

while condition:
    # loop body
```

## Code Examples
```python
for i in range(5):
    print(i)   # 0 1 2 3 4

fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
    print(fruit)

count = 0
while count < 3:
    print(count)
    count += 1   # 0 1 2
```

## Worked Example
```python
total = 0
n = 1
while n <= 5:
    total += n
    n += 1

print(total)  # 15 (1+2+3+4+5)
```
Each iteration adds the current value of `n` to `total`, then increments `n`, stopping once `n` exceeds 5.

## Visual/Conceptual Explanation
[Placeholder: a circular arrow diagram showing "check condition -> run body -> update -> check condition again", looping back until the condition becomes False.]

## Real-World Applications
- Processing every item in a dataset (e.g., every row in a CSV file).
- Repeating an action until a user provides valid input.
- Running a fixed number of training steps in a machine learning loop.

## Advantages
- `for` loops are concise and safe for iterating over known collections, since they can't accidentally run forever.
- `while` loops are flexible for situations where the number of iterations isn't known in advance.

## Limitations
- `while` loops risk infinite loops if the condition never becomes false due to a logic error.
- Loops over very large datasets can be slow in pure Python compared to vectorized operations (e.g., NumPy array operations).

## Common Mistakes
- Forgetting to update the loop variable inside a `while` loop, causing an infinite loop.
- Using a `while` loop when a `for` loop would be simpler and safer for iterating over a known collection.
- Off-by-one errors when using `range()`, such as forgetting that `range(5)` produces 0 through 4, not 1 through 5.

## Best Practices
- Prefer `for` loops when iterating over a known collection or a fixed range.
- Reserve `while` loops for cases where the stopping condition depends on something computed during the loop (e.g., user input, convergence checks).
- Always double check that a `while` loop's condition will eventually become false.

## Interview Questions
1. When would you use a `while` loop instead of a `for` loop?
2. What does `range(2, 10, 2)` produce?
3. What causes an infinite loop, and how would you fix one?

## Practice Problems
1. Write a `for` loop that prints the squares of numbers from 1 to 10.
2. Write a `while` loop that keeps asking the user for input until they type "quit".
3. Use a `for` loop with `range()` to print all even numbers between 1 and 50.

## Quiz (MCQs)
1. What does `range(5)` produce when iterated?
   a) 1, 2, 3, 4, 5  b) 0, 1, 2, 3, 4  c) 0, 1, 2, 3, 4, 5  d) 1, 2, 3, 4
   **Answer: b) 0, 1, 2, 3, 4**
2. What is required for a `while` loop to terminate?
   a) A `return` statement  b) The condition must eventually evaluate to False  c) A `break` statement is mandatory  d) Nothing, while loops always terminate automatically
   **Answer: b) The condition must eventually evaluate to False**
3. Which loop type is generally preferred when iterating over a list of known length?
   a) while loop  b) for loop  c) Both are equally preferred  d) Neither, use recursion instead
   **Answer: b) for loop**

## Summary
`for` loops iterate directly over a sequence's elements, while `while` loops repeat based on a condition that's checked before each iteration. Choosing the right loop type — and avoiding infinite loops — is a core programming skill.

## Related Topics
- Loop Control Statements
- Conditional Statements
- Iterators & Generators

## Further Reading
- Python official documentation, "for Statements" and "while Statements" sections of the tutorial.
