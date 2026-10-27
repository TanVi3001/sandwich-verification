# Maintainer scripts

`build_fixtures.py` constructs the synthetic fixtures using a rational-arithmetic
oracle without importing `sandwich_verification`. It uses exclusive creation;
running it on the checked-in fixture directory intentionally fails rather than
overwriting observations. Use a separate reviewed destination when developing
new fixture versions, and explain any changes to expected evidence.

Routine commands use the installed package:

```powershell
uv sync --frozen
uv run sandwich-verification doctor
uv run sandwich-verification demo
uv run python -m unittest discover -s tests -v
```

There are no scripts that submit transactions, repair counterfactual nonces,
train an AI model, or claim historical EVM replay.
