---
description: Codex checks a plan file against your code and changes nothing
argument-hint: '[PLAN.md] [what to look at]'
disable-model-invocation: true
allowed-tools: Bash(review-plan:*), Read, Glob
---

Let Codex review a plan. What the user typed: $ARGUMENTS

1. Find the plan file: the path the user typed. If there is none, use the plan file of this chat if you know its path.
   Otherwise run `review-plan --list`, show the result and ask which one. Do not guess.
2. Run this with the Bash tool, in the project folder, with `run_in_background: true` (it can take some minutes):
   `review-plan "PATH" "WHAT TO LOOK AT"` (leave the second part out if the user typed none).
   Tell the user in one line that Codex is reviewing.
3. When it ends, show Codex's answer complete and unchanged. If it failed, show the error; do not write a review yourself.
4. Then stop. Do not change the plan or any code until the user says which points to take.
