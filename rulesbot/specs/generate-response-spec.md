# Spec: `generate_response()`

**File:** `generator.py`
**Status:** Spec incomplete — fill in all blank fields before implementing

---

## Purpose

Given a user query and a list of retrieved rule chunks, generate a response that directly answers the question using only the retrieved text as context. The response must be grounded — it should not draw on the model's general knowledge of board games, only on what was retrieved.

---

## Input / Output Contract

**Inputs:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | `str` | The user's original question |
| `retrieved_chunks` | `list[dict]` | Ranked list of chunks from `retrieve()`, each with `"text"`, `"game"`, and `"distance"` |

**Output:** `str`

A plain string containing the response to show the user. The response should:
- Answer the question using only the retrieved rule text
- Identify which game the answer comes from
- Acknowledge clearly when the answer is not found in the loaded rules

Returns a fallback string (not an error) when `retrieved_chunks` is empty.

---

## Design Decisions

*Complete the fields below before writing any code. Use your AI tool in Plan or Ask mode to help you reason through what belongs here — but the decisions are yours.*

---

### Context formatting

*How will you format the retrieved chunks before passing them to the LLM? Describe the structure — not the code. Consider: will you label chunks by game? Include distance scores? Separate chunks with delimiters?*

```
Each retrieved chunk is separated by a blank line and prefixed with its
source game in brackets, e.g.:

[Catan] When a 7 is rolled, no one collects any resources...

[Pandemic] If the last disease cube of a color is placed on a city...

Distance scores are NOT included in the context sent to the model — they're
a retrieval-quality signal for me/the logs, not something the LLM needs to
"reason" about. Including raw distance numbers risks the model treating a
0.71 score as meaningful evidence rather than ignoring weak matches, which
is a job for the retrieval/filtering step, not the prompt.
```

---

### System prompt — grounding instruction

*Write the exact system prompt instruction you will use to prevent the model from answering beyond the retrieved text. This is the most important design decision in this function.*

```
Answer the user's question using ONLY the rule text provided in the context
below. Do not use any knowledge about these games from your own training —
even if you believe you know the answer, treat the provided context as your
only source of truth. If the context does not contain enough information to
answer the question, say so explicitly instead of guessing or filling in
gaps from what you already know about board games.
```

---

### System prompt — citation instruction

*Write the exact instruction you will use to tell the model to identify which game its answer comes from.*

```
At the end of your answer, state which game's rulebook the answer came
from, in this exact format: [Source: <Game Name>]. If the context contains
chunks from more than one game, cite all games whose content you actually
used — do not cite a game whose chunk you did not draw on.
```

---

### Fallback behavior

*What should the response say when the answer isn't found in the loaded rule books? Write the exact fallback message.*

```
"I don't have information about that in the rulebooks I have access to.
You may want to check the official rulebook for the specific game you're
asking about."
```

---

### Handling low-relevance chunks

*`retrieved_chunks` may include chunks with high distance scores (weak relevance). Will you filter these out before building context, pass them all in, or handle them another way? What are the tradeoffs?*

```
Filter out chunks with distance > 0.5 before building context, using the
threshold in Milestone 2's spec. Rationale: a weak match doesn't just fail
to help — it actively gives the model plausible-looking material to weave
into a wrong answer. If filtering leaves zero chunks, skip generation
entirely and return the fallback message directly, without calling the LLM.

Tradeoff: a real question near the threshold boundary might get dropped
when a slightly-loose chunk would've actually answered it. I'm choosing to
bias toward "admit I don't know" over "risk a confident wrong answer,"
which fits a rules-arbiter tool where being wrong is worse than being
unhelpful.
```

---

### Message structure

*Describe how you will structure the messages list for the API call — what goes in the system message vs. the user message?*

```
system message: the grounding instruction + citation instruction, concatenated.
user message: "Context:\n{formatted chunks}\n\nQuestion: {query}"

Nothing else goes in the system message — no persona, no tone instructions —
because every extra sentence in the system prompt is one more thing that
could dilute the grounding instruction's force.
```

---

## Implementation Notes

*Fill this in after implementing and testing.*

**Test query and response:**

```
Query: [your test query]
Response: [abbreviated response]
Correctly grounded? [yes / no]
Cited the right game? [yes / no]
```

**One thing you changed from your original spec after seeing the actual output:**

```
[your answer here]
```
