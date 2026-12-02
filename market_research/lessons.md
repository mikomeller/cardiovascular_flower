<!--
Author:    Miko Meller
Version:   0.1.0
Purpose:   Lessons learned (corrections and the rules that prevent repeats) for the CardioFlow project work
Filename:  lessons.md
Pathname:  cardiovascular_flower/market_research/lessons.md
-->

# Lessons Learned

Kept next to `todo.md`, because the project rule is "no new folders in the root" (so not in `doc/tasks/`).

## 2026-12-02: Wrong assumption about which GitHub account is connected
- **What went wrong:** the visible repos belonged to `indietonne2` and `Tfitconsult`, so I assumed one of those was the GitHub account connected to Claude. I then advised adding a collaborator. In fact the connected account is `mikomeller`, and those owners are organisations it belongs to, where the Claude GitHub App is installed.
- **Root cause:** the repo list shows repos where the app is installed **and** the user has access. Repo owners in that list can be organisations, not the user's own login.
- **Rule:** never infer the connected GitHub account from the repo owners listed. Ask the user, or check which accounts and organisations the Claude GitHub App is installed on, before suggesting collaborator changes.
