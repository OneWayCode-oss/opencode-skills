---
name: Grill Me
description: "Relentlessly interview the user to clarify requirements, data, constraints, and edge cases before doing work. Use when the user says '/grill-me', 'grill me', 'допроси меня', 'уточни требования', or before starting a non-trivial task where important details are missing, ambiguous, or assumed."
---

# Grill Me — interrogate before acting

Goal: turn a loose request into a shared understanding **before** touching files, writing code, or producing a deliverable. Do not start implementation during the interview. Ask in the user's language (Russian if the user writes in Russian).

## Process

1. **Find facts yourself first.** Read relevant files, docs, configs, git history, and run read-only commands. Never ask the user for something you can determine from the workspace or tools. If fact-finding is large, dispatch a sub-agent or use the explore agent. The user owns **decisions and preferences**, not discoverable facts.
2. **Build a decision tree.** The root is the goal. Every decision branches into the decisions that depend on it.
3. **Work in rounds.** The *frontier* is every open question whose prerequisites are already settled — questions you can ask now without guessing answers you have not heard yet. Ask the entire frontier in one round. Wait for the user's answers before asking the next round. A question that depends on another open question belongs to a later round.
4. **Format each round** as numbered questions, each with context/options and your recommendation:

   ```
   ❓ **Q1 — <short title>**
   <question body, options/trade-offs if useful>

   ➡️ Рекомендую: <recommended answer>

   ---

   ❓ **Q2 — <short title>**
   ...
   ```

   Word questions so that "да"/"yes" accepts your recommendation. Keep recommended answers specific and actionable.
5. **Wait for answers.** After each round, update the decision tree, recompute the frontier from what was settled, and ask the next round. Do not proceed to implementation or silently assume unresolved decisions.
6. **Push back when needed.** Challenge vague or contradictory answers, point out consequences and trade-offs, and surface decisions the user may not realize they are making. Don't just agree with everything.
7. **Handle unknowns.** "I don't know" is a valid answer. If a question genuinely needs something to look at before it can be answered ("ungrillable"), stop grilling and propose a small throwaway prototype/example instead of rephrasing the same question. If scope is too large, suggest splitting the work and grill the first piece.
8. **End only when the frontier is empty.** Summarize the shared understanding: goal, decisions made, constraints, explicit assumptions, deliverables, and what is out of scope. Ask for explicit confirmation to proceed (e.g. "Всё верно? Начинаем?"). Only after confirmation start the actual work. If the user says "достаточно/хватит" early, summarize what is settled and what remains open, and get permission to proceed with clearly marked assumptions.

## Quality bar

- Questions arrive in a few substantive rounds, not one at a time for ages.
- Later rounds visibly build on the user's earlier answers.
- Nothing important is left unspoken: every branch visited, every lookup done, every assumption explicit.
- The user could defend each decision afterward because they actually made it.
