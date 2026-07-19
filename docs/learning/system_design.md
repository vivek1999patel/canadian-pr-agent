# System Design

## Architecture Diagram Approaches

### Bottom-Up
Start with individual components such as database, APIs, agent, data layer, etc. and work upward. This works well when you're very familiar with technologies that will be required to build the system.

- Risk: produces "tech-first" thinking — you pick a tool and fit the problem to it, rather than choosing the tool based on what the problem needs
- Can anchor you to existing components too early, especially when redesigning

### Top-Down
Start with a high-level view of how components will connect and interact with each other and progressively zoom in to specific components. This is how experienced engineers approach it because the high-level view forces you to have a solid understanding of the problem and requirements that you're solving through a system.

- When you work on an individual component, it allows you to do research to choose the right tool and tech versus having the knowledge of the right tool upfront — meaning you make those choices with full context, knowing what the component needs to do within the system before evaluating whether a tool fits
- Considered the industry best practice, especially for production system design

**When to deviate:** If you're spiking on an unfamiliar technology, it's fine to go bottom-up on that one component to understand its capabilities, then bring those learnings back into the top-level design.

---

## The 4 Diagram Types (Zoom Progression)

These are not all at the same level of abstraction — think of them as progressively zooming in:

### 1. Context Diagram (Zoom level 1)
The system as a black box. Shows external actors and systems that interact with it — users, third-party APIs, databases outside your control. Answers: *what does this system touch and who uses it?*

### 2. Component Diagram (Zoom level 2)
Opens the black box. Shows the major internal components and how they connect to each other. Answers: *what are the building blocks and how do they talk to each other?*

### 3. Data Flow Diagram
Shows how data moves through the components defined in the component diagram. This is less a separate step and more a lens applied on top of the component diagram — it validates that your component design actually supports the required data flows. Often drawn alongside or right after the component diagram.

### 4. Component Deep-Dives (Zoom level 3+)
Zooms into one component at a time with internal details — e.g., the data layer's schema, the agent's node graph, the retrieval pipeline's steps. Only done after the component and data flow diagrams are agreed on.

---

## Practical Order for This Project

```
1. Context diagram    → the app as a black box, external actors
2. Component diagram  → internal components and connections
3. Data flow diagram  → how data moves through those components
4. Deep-dives         → one component at a time (data layer, agent, retrieval, etc.)
```

Steps 2 and 3 are what's typically referred to as "the system design." Don't go to step 4 until steps 2 and 3 are agreed on — otherwise you risk designing a component that doesn't fit the overall system.
