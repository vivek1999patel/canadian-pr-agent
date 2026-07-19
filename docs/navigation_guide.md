# Navigation Guide: Rebuilding the Canadian PR Agent
### From POC to Production — A Self-Directed AI Engineering Curriculum

---

## The Core Principle

> **You are the engineer. Claude Code is your senior colleague, not your replacement.**
> You make every architectural call. Claude stress-tests it, fills gaps, and teaches you what you don't know yet.

Before every Claude Code session, ask yourself one question:

**"Am I about to learn something, or about to skip learning something?"**

If the answer is "skip," stop and do it yourself first.

---

## The Line Between Delegating and Outsourcing

| Lean on Claude freely | Do yourself, Claude as sounding board only |
|---|---|
| Researching the landscape (vector DBs, eval frameworks, agent patterns) | Defining your own requirements *before* researching |
| Explaining unfamiliar concepts | The actual architecture decisions |
| Reviewing code/decisions *after* you've made them | Writing core retrieval/agent logic |
| Debugging once you're genuinely stuck | Designing your eval criteria |
| Summarizing papers / engineering blog posts | Writing your decision logs |

**Rule of thumb:** Spend at least 30 minutes genuinely stuck before asking Claude anything. What you learn in that struggle is irreplaceable — even if all you learn is what you don't know.

---

## How Claude Code Should Behave, By Phase

| Phase | Claude's Role | Your Role |
|---|---|---|
| Design | Stress-tests your architecture, surfaces failure modes | Propose the design first |
| Implementation | Reviews after you write the skeleton/logic | Write interfaces and core logic yourself |
| Debugging | Walks through traces, asks "what is the agent actually doing here" | Sit with the bug 30 min before asking |
| Evaluation | Helps design test cases, explains metrics | Decide what "good" means for your use case |
| Production/Ops | Helps you think like an SRE for AI systems | Design the monitoring/alerting strategy using your RBC SRE background |

**Prompting discipline that keeps Claude in "co-pilot" mode, not "autopilot":**

- Design: *"I'm choosing [A] over [B] because [X]. What am I not seeing? What's the failure scenario for each?"*
- Implementation: *"Review this function — don't rewrite it. What assumption does it make that could break in production?"*
- Debugging: *"Here's the trace. Walk me through what the agent is doing at each step and where the reasoning breaks down."*
- Evaluation: *"My faithfulness score is 0.6. What are the most likely root causes given this retrieval architecture?"*

**Golden rule:** Never let Claude write something you can't fully explain in an interview. If you can't explain it, have Claude teach it to you *before* moving forward — not after.

---

## The Rebuild Roadmap

| Phase | What You Build | What You Learn |
|---|---|---|
| 1. Design | Architecture doc, data flow, failure modes | System design for AI apps |
| 2. Data layer | Scraper v2, chunking strategy, embedding pipeline | How data quality drives retrieval quality |
| 3. Retrieval | Hybrid search tuning, reranking, context window mgmt | RAG internals |
| 4. Agent | LangGraph redesign — state, retries, fallbacks | Agentic reliability patterns |
| 5. Evaluation | Eval dataset, RAGAS metrics, regression suite | RAG/agent evaluation |
| 6. Observability | LangSmith tracing, dashboards, alerting | AI-native monitoring |
| 7. Deployment | Dockerized, CI/CD, cost controls, rate limiting | Productionizing LLM apps |

---

## Things the Best Engineers Do That Are Easy to Skip

- **Read before building.** Before designing each phase, read 1-2 engineering blog posts or papers from teams who've solved this in production (Notion, LinkedIn, Cohere, etc.). Borrow their vocabulary and failure-mode awareness — don't copy their solution.
- **Read other people's production code.** LangGraph's own source, LlamaIndex's eval modules, Haystack's pipeline abstractions. Your own project won't surface every pattern.
- **Think in failure modes, not features.** Before building anything: what breaks first? What breaks silently? What breaks at scale?
- **Know when *not* to use an LLM.** A regex, a rule-based filter, or a deterministic function is sometimes the better engineering call. This judgment is itself a skill.
- **Explain every decision in plain English.** If you can't explain your retrieval strategy to a non-technical PM in two sentences, you don't fully understand it yet. This is also exactly what interviewers test.
- **Treat decisions as reversible vs. irreversible.** Vector DB choice = mostly reversible, move fast. Chunking/embedding strategy = expensive to undo, slow down here.

---

## The Decision Log (Keep This Running Throughout)

After every major decision, write 3-4 sentences in a `decisions.md` file in your repo:

```
## [Date] — [Decision]
**Chose:** ...
**Why:** ...
**Alternatives considered:** ...
**What would make me reconsider this in 6 months:** ...
```

This becomes:
1. Your learning record (proof you understood, not just executed)
2. Your interview prep material (a real story for every architectural choice)
3. A way to catch, in hindsight, which decisions you actually owned vs. let Claude make for you

---

## A Quick Self-Check Before Any Claude Code Session

- [ ] Have I defined what I'm trying to decide/build, in my own words, first?
- [ ] If this is implementation — have I written the interface/skeleton myself?
- [ ] If this is research — do I have my own evaluation criteria before asking Claude to compare options?
- [ ] If this is debugging — have I spent real time stuck before asking?
- [ ] After this session, can I explain the outcome to an interviewer without looking at the code?

If you can't check the last box, stop and close the gap before moving to the next task.