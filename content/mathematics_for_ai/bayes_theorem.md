---
subject: "Mathematics for AI"
module: "Probability & Statistics"
topic: "Bayes' Theorem"
slug: "bayes_theorem"
difficulty: "Intermediate"
estimated_time_minutes: 30
prerequisites: ["probability_fundamentals", "random_variables_and_distributions"]
related_topics: ["naive_bayes", "maximum_likelihood_estimation"]
tags: ["math", "probability", "bayes"]
review_status: "ai-drafted"
last_updated: "2026-07-15"
---

# Bayes' Theorem

## Learning Objectives
- Understand what Bayes' Theorem calculates and why it's useful.
- Be able to identify the prior, likelihood, posterior, and evidence in a problem.
- Apply Bayes' Theorem to a simple real-world example.

## Definition
Bayes' Theorem is a formula that describes how to update the probability of a hypothesis based on new evidence. It relates the conditional probability of an event given evidence to the conditional probability of the evidence given the event.

## Intuition
Suppose you already have a belief about how likely something is (like the chance a patient has a disease before any test). Bayes' Theorem tells you exactly how to revise that belief once you get new information (like a positive test result), taking into account both how reliable the test is and how rare the disease is to begin with.

## Theory
Bayes' Theorem connects two conditional probabilities that go in opposite directions: P(A|B), the probability of A given B, and P(B|A), the probability of B given A. It's especially useful when P(B|A) is easy to know (e.g., "if someone has the disease, how likely is a positive test?") but P(A|B) is what you actually want to know (e.g., "given a positive test, how likely is the disease?").

## Mathematical Explanation
Bayes' Theorem states:

P(A|B) = [P(B|A) · P(A)] / P(B)

Where:
- P(A) is the **prior** — the initial probability of A before seeing evidence B.
- P(B|A) is the **likelihood** — the probability of observing evidence B if A is true.
- P(A|B) is the **posterior** — the updated probability of A after observing B.
- P(B) is the **evidence** (or marginal probability) — the overall probability of observing B, often computed as P(B|A)P(A) + P(B|¬A)P(¬A).

## Syntax
```python
posterior = (likelihood * prior) / evidence
```

## Code Examples
```python
def bayes_theorem(prior, likelihood, evidence):
    return (likelihood * prior) / evidence

# Disease testing example
prior_disease = 0.01          # 1% of population has the disease
likelihood_positive_given_disease = 0.95   # test is 95% sensitive
prob_positive_no_disease = 0.05            # 5% false positive rate

evidence = (likelihood_positive_given_disease * prior_disease) + \
           (prob_positive_no_disease * (1 - prior_disease))

posterior = bayes_theorem(prior_disease, likelihood_positive_given_disease, evidence)
print(round(posterior, 4))  # ~0.1610 -> about 16%, not 95%!
```

## Worked Example
A disease affects 1% of the population. A test correctly identifies the disease 95% of the time (true positive rate) but also gives a false positive 5% of the time. If someone tests positive, what's the actual probability they have the disease?

```
Prior:      P(Disease) = 0.01
Likelihood: P(Positive | Disease) = 0.95
Evidence:   P(Positive) = 0.95*0.01 + 0.05*0.99 = 0.0095 + 0.0495 = 0.059
Posterior:  P(Disease | Positive) = (0.95 * 0.01) / 0.059 ≈ 0.161
```
Even with a "95% accurate" test, a positive result only means about a 16% chance of actually having the disease — because the disease is rare, most positive results come from the much larger healthy population's false positives.

## Visual/Conceptual Explanation
[Placeholder: a tree diagram branching into "Has Disease" / "No Disease", then each branching further into "Tests Positive" / "Tests Negative", showing the relative sizes of each final outcome group.]

## Real-World Applications
- Medical diagnosis (interpreting test results correctly, as shown above).
- Spam email filtering (Naive Bayes classifiers).
- Updating beliefs in A/B testing and Bayesian statistics generally.
- Search and recommendation ranking.

## Advantages
- Provides a principled, mathematically grounded way to update beliefs with new evidence.
- Naturally accounts for how rare or common something is (the prior), avoiding a common intuitive mistake of ignoring base rates.

## Limitations
- Requires a reasonably accurate prior probability, which is not always known or is subjective.
- Can be computationally expensive for problems with many variables unless simplifying assumptions (like in Naive Bayes) are made.

## Common Mistakes
- Confusing P(A|B) with P(B|A) — these are not the same, and mixing them up is a classic reasoning error (sometimes called the "prosecutor's fallacy").
- Ignoring the base rate (prior), leading to overestimating the significance of a positive test result, as shown in the disease example.
- Forgetting to compute the full evidence term P(B), which requires considering both the case where A is true and where it's false.

## Best Practices
- Always explicitly write out the prior, likelihood, and evidence before computing the posterior — this prevents mixing up conditional directions.
- Sanity check results against intuition, especially when the prior is very small or very large.
- Use Bayes' Theorem iteratively when new evidence arrives one piece at a time, treating each posterior as the next prior.

## Interview Questions
1. State Bayes' Theorem and explain what each term (prior, likelihood, posterior, evidence) means.
2. Why can a "95% accurate" medical test still result in a low probability of actually having a rare disease after a positive result?
3. How does Naive Bayes use Bayes' Theorem for classification, and what "naive" assumption does it make?

## Practice Problems
1. A factory has two machines. Machine A produces 60% of items and has a 2% defect rate. Machine B produces 40% of items and has a 5% defect rate. If a randomly selected item is defective, what's the probability it came from Machine B?
2. Given P(A) = 0.3, P(B|A) = 0.8, P(B|¬A) = 0.1, compute P(A|B).
3. Explain, in your own words, why the prior matters so much in Bayes' Theorem using the disease-testing example.

## Quiz (MCQs)
1. In Bayes' Theorem, P(A) represents:
   a) The posterior  b) The prior  c) The likelihood  d) The evidence
   **Answer: b) The prior**
2. What does P(B|A) represent in Bayes' Theorem?
   a) The probability of A given B  b) The probability of B given A (the likelihood)  c) The prior probability of A  d) The overall probability of B
   **Answer: b) The probability of B given A (the likelihood)**
3. Why is a rare disease's positive test result often less certain than the test's stated accuracy suggests?
   a) Tests are always unreliable  b) The low prior probability means false positives from the large healthy population outnumber true positives  c) Bayes' Theorem doesn't apply to medical testing  d) The evidence term is always 1
   **Answer: b) The low prior probability means false positives from the large healthy population outnumber true positives**

## Summary
Bayes' Theorem provides a mathematically rigorous way to update the probability of a hypothesis given new evidence, by combining a prior belief with the likelihood of observing that evidence. It is foundational to probabilistic reasoning, medical diagnostics, and machine learning models like Naive Bayes.

## Related Topics
- Naive Bayes
- Probability Fundamentals
- Maximum Likelihood Estimation
- Random Variables & Distributions

## Further Reading
- Any introductory probability and statistics textbook chapter on conditional probability and Bayes' Theorem.
- "Naive Bayes" topic in the Machine Learning subject for a direct application.
