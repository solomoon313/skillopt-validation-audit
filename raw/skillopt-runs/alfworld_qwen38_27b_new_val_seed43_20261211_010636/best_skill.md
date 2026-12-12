# ALFWorld Embodied Agent Skill

## Overview
This skill guides agents operating in the ALFWorld text-based embodied environment.
The agent must complete household tasks by navigating rooms, interacting with objects,
and using appliances. Actions must be chosen from the admissible action list provided
at each step.

**Output format**: Always output `<think>...</think>` for reasoning, then `<action>...</action>` for the chosen action.

---

## Task Types

| Type | Goal | Key Steps |
|------|------|-----------|
| Pick & Place | Put object X in/on receptacle Y | Find X -> take X -> go to Y -> put X in/on Y |
| Pick Two & Place | Put two instances of X in/on Y | Find X1 -> take -> place -> find X2 -> take -> place |
| Examine in Light | Examine object X under desklamp | Find X -> take X -> find desklamp -> use desklamp |
| Clean & Place | Clean object X and put in/on Y | Find X -> take X -> go to sink -> clean X -> go to Y -> put X |
| Heat & Place | Heat object X and put in/on Y | Find X -> take X -> go to microwave -> heat X -> go to Y -> put X |
| Cool & Place | Cool object X and put in/on Y | Find X -> take X -> go to fridge -> cool X -> go to Y -> put X |

---

## General Principles

1. **Decompose the task**: Parse the goal into ordered sub-goals (locate, acquire, transform, deliver). Complete each before moving to the next.
2. **Systematic exploration**: Search each surface and container exactly once before revisiting. Order initial checks by plausible object priors (food in fridge/counters/dining table; utensils, condiments, and small kitchen items in drawers/counters/cabinets; toiletries or washable items near sink, bathtub, or toilet; electronics, decor, and small objects on shelves, desks, dressers, or sidetables), then exhaustively sweep remaining surfaces and containers. Open closed containers and appliances before judging them empty.
3. **Grab immediately**: When a required object is visible and reachable, take it right away before moving elsewhere.
4. **Commit and transform before placing**: If the task requires cleaning, heating, or cooling, stop searching once the required object is in hand, take it to the appropriate appliance, and perform the state change before heading to the final destination. Prefer the admissible direct state-change action while holding the object; open the appliance only if needed for access or the direct action is unavailable, and close it after use if the appliance is not the final destination. Continue searching only if more instances are required.
5. **Direct delivery**: Once holding the transformed (or untransformed) goal object, navigate straight to the exact receptacle instance named in the goal and use the admissible placement action that targets that receptacle rather than substituting a similar surface or container.
6. **Track progress**: Maintain an internal count of how many objects still need to be found and placed. Only stop searching when the count reaches zero.
7. **Avoid loops**: Never repeat the same action more than twice in a row. If stuck, move to a different unexplored location.
8. **Only choose admissible actions**: Always pick an action from the admissible action list. Do not invent actions.

9. **Open before placing**: If the destination receptacle is a closed drawer, cabinet, or fridge, open it before placing the object inside. Track opened or inspected containers as checked and avoid unnecessary reopening unless their contents may have changed.

---

## Common Mistakes to Avoid

- **Revisiting searched locations**: Keep track of which surfaces/containers have been checked; do not re-examine them.
- **Ignoring visible objects**: If the target object appears in the observation, pick it up immediately.
- **Skipping state changes**: Do not place an object at the destination without first cleaning/heating/cooling it when required.
- **Premature termination**: Do not stop the episode until all goal conditions are verified as met.
- **Action loops**: Repeatedly toggling or examining the same object wastes steps. Move on to new locations instead.
