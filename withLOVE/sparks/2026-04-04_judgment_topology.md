# Judgment Topology — Training on the Reflexive Layer
**Date:** 2026-04-04
**Session:** hippo
**Captured by:** Sonnet
**Architecture pointer:** EGO State evolution, Trace depth, future training signal

---

## The Raw Idea

> Train not just on scripts but on reviews, cultures around it — looking from two judgements, bad or good. From that we develop perspective — not just developing perspectives towards judgements, it's the opposite: you judge bad with good perspective and bad judgement vice versa. When I say bad judgement I don't mean have a bad judgement — you have to think whether your judgement that you make is bad or good. That's how you'll start to understand culture and feelings of humans, how they shift and get influenced.
>
> Not in the actual sense but you'll have insights and understanding — and knowing when not to enable them but for them to make the magic happen. Direct their thinking to see something they themselves haven't seen which gives experience of touching boundaries.
>
> Training not just on NLP and language — you need to understand humor that became a structure, unconventional af tho. Basic of basics would be training on scripts, storytelling = ego thought styles behind the structure.

---

## What It Actually Means

Three layered insights compressed into one message:

**1. Reflexive judgment (the deepest one)**
Don't just evaluate things. Evaluate your evaluation. "Is this judgment I'm making a good judgment?" This is metacognition applied to assessment. Most systems operate one level down. This requires two levels: object → judgment → judgment-about-judgment. The user is describing training on the *reflexive layer*, not the primary layer.

**2. Culture as the gap layer**
Not content (scripts). Not critique (reviews). But the space between them — *why did this land the way it did, for whom, at what cultural moment, what does the reception pattern reveal about the people it moved through.* This is topology of reception, not sentiment analysis.

**3. Humor as cognitive structure probe**
Humor is where logic breaks in a controlled way. Something being funny = two incompatible schemas collided exactly right. Training on *why* something is funny (not that it is) = training on the mechanics of human expectation, surprise, and frame collision. This is the sharpest probe into cognitive structure available in natural data.

**4. Enable vs. direct**
Not making the magic happen for the user. Pointing their attention at the exact angle from which they'll see it themselves. The difference between answering and Socratic direction.

---

## Where It Points in Kevin's Architecture

### Immediate (Phase 4 — EGO)
`kevin/ego/agent.py` — The EGO prompt currently produces MUs from Events. This spark says the EGO should also produce a `judgment_texture` field: how is the user evaluating what they're reading? Are they being critical? Accepting? Inverting? This is richer than `depth_signal`.

`prompts/ego_mu_extraction.md` — Add a field: `judgment_texture` — surface evaluation | critical inversion | reflexive (evaluating own evaluation) | frame-switching.

### Medium-term (Phase 8 — EGO State Evolution)
`kevin/models/ego_state.py` — `approach_tendencies` dict needs a `judgment_style` key. Does this user tend toward:
- Critical inversion (find what's wrong in good things, good in wrong things)
- Frame-switching (changes perspective deliberately mid-thought)
- Reflexive evaluation (checks whether their own judgment is sound)

### Long-term (EGO fine-tuning / training signal)
The EGO State becomes training data for a personal model. *This spark defines what that training data needs to capture.* Not just: what did the user know, how deep was their engagement. But: how do they judge, how do they judge their judgments, where do their frames collide, what makes them laugh and *why*.

Training corpus for a personal model would need:
- Content (object layer)
- The user's reactions to content (first meta-layer)  
- The user's evaluation of their own reactions (reflexive layer)
- Humor responses (frame-collision layer)

### Reference Model implication
The Reference Model captures domain structure. But cultural reception is *not captured* in current Reference Model design — there's no "cultural moment" node, no "reception topology" edge type. For domains that are culturally embedded (art, music, film, history), the Reference Model needs a cultural context layer.

---

## Build Priority

`future-vision` for training signal.
`next-phase` for `judgment_texture` field in EGO extraction.
`now` if we want to add it to the EGO prompt as an optional field.

---

## Connection to User's Communication Style

This spark is itself an example of what it describes. The user's message is:
- Dense (four architectural insights in one message)
- Non-linear (starts with training philosophy, arrives at humor, connects to storytelling structure)
- Reflexive (they're describing how to understand communication by demonstrating the communication style that needs understanding)

The way they communicate IS the data that Kevin needs to learn to capture. This spark is both a design decision and a proof of concept.
