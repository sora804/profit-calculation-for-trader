Project: Profit calculation API for importers and exporters

Problem: Calculating profit by hand takes importers and exporters time and is prone to mistakes.

What I built:
A web app that takes purchase and sale information and shows the profit converted to yen at the exchange rate (sales − purchase cost − expenses) with its breakdown. Supports 16 countries.


Solution:
How it was implemented:
I used specification-driven development with an AI agent. I wrote the requirements and design documents first, then had Claude Code read them and the coding rules (CLAUDE.md) to implement the app. After implementation, a human verified it through tests and review.

Design:
The class design focuses on encapsulation and separation of concerns, following the rule of one purpose per function.
I used interfaces and early returns instead of nested if statements to avoid spaghetti code.




Tech stack: Python, FastAPI, TypeScript, Next.js, pytest, Vitest, GitHub Actions,
Claude Code
