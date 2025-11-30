
# User Study Protocol (Template)

This document corresponds to the "user acceptability" evaluation described in the project proposal.

## Goal

Evaluate how acceptable and useful the generated meal plans are for real users, and compare:
- Greedy baseline
- Hybrid MILP
- (Optional) Current tools or manual planning

## Participants

- 5–10 participants (students or friends)
- Each participant provides their approximate per-meal calorie needs.

## Procedure

1. For each participant, generate 1–2 day plans using:
   - Greedy baseline
   - Hybrid MILP
2. Present the plans in random order (A/B) without revealing which method produced which plan.
3. Ask the participant to rate each plan on a 1–5 Likert scale for:
   - Nutritional suitability
   - Variety / repetition
   - Ease of preparation
   - Overall satisfaction
4. Optionally, ask open-ended questions:
   - "What would you change in this plan?"
   - "Did the plan respect your pantry and preferences?"

## Data Recording

Create a spreadsheet with columns:
- participant_id
- method (greedy / hybrid)
- day_index
- satisfaction_score_1_5
- variety_score_1_5
- ease_score_1_5
- comments

## Analysis

- Compute mean and standard deviation for each score by method.
- Use simple effect-size metrics (e.g., difference in means) to discuss which method is preferred.
- Summarize common comments about strengths/weaknesses of each method.

## Ethics Note

This is a low-risk classroom project; make sure participants understand that:
- Plans are suggestions only and not medical advice.
- They can stop at any time and do not need to follow any plan in real life.
