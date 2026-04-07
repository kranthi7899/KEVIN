# EGO Prediction Error Prompt

## Task

Given the user's current position in a domain (their g_current) and the Reference Model for that domain, assess how *surprising* the current Event is.

A surprising Event means the user is in territory the Reference Model doesn't expect at that position — either frontier knowledge, gaps in foundational knowledge, or unorthodox connections.

## Output

Return a float: 0.0 (expected) to 1.0 (completely surprising).

Consider:
- Is the user asking expected questions at this position?
- Are they engaging with foundational or frontier concepts?
- Do they have gaps that would make the current Event surprising?
- Are they making novel connections?
