---
name: frontend-craft
description: How to plan, build and prove a user interface - pages, components, forms, dashboards, admin tools. Use when creating or changing anything a person sees or operates.
---

# Frontend Craft

These are aims and ways to judge, not a look. The project owns its identity: colours, type, imagery, signature motion and exceptions live in its own files and win over any default here. Numbers marked *default* are starting points; change one when the project has a reason, and say so.

## 1. Frame

- Read the project's identity and UI notes, then open the screen as it is now.
- Say in one sentence who is here and what they came to do. If a screen needs two sentences, question the screen.
- List the states it has to handle: first visit, loading, empty, partial, error, success, signed out, offline.
- With no identity written down, propose one and agree it before building.

Done when the sentence and the list of states exist.

## 2. Shape

- **Order survives greyscale.** The eye should find the main thing without colour. Spend emphasis on one thing.
- **Things that act alike look alike,** and each colour keeps one meaning.
- **Real content first.** Build with the true names, prices, pictures and longest strings. What can be removed without losing information is decoration; keep it only on purpose.
- **Spend boldness once.** One signature moment is remembered; five compete.
- **Give before asking.** Show the value, then ask for the contact detail.
- **Words come from the reader's language.** Write what a person would say, and read it aloud. A button names what happens next.

Done when a stranger could tell from one screenshot what to do here.

## 3. Build

- **The screen tells the truth.** Label, picture, price and count come from one source, so they cannot disagree. Every option that can be chosen changes something visible, or says why it cannot.
- **State survives.** Decide where each piece of state lives, then make it survive Back, reload, a shared link, a language switch, closing a dialog, an ended session and a second window. What a person can link to belongs in the address. Typed work is never lost.
- **Every action answers,** within the moment it was made: pressed, working, done, or failed with the way forward. A double click acts once. A failure is never silent.
- **Reachable by everyone.** Native elements first. Visible focus, sensible order, names for controls, text contrast 4.5:1 (3:1 when large), meaning never by colour alone, reduced motion respected. Touch targets 44 px (*default*). Opening a dialog puts focus where the person starts; closing returns it.
- **Input kinds are equal.** Hover has a tap and keyboard counterpart. A swipe that scrolls the page changes no slider, map or 3D view it passes over.
- **Layout holds still.** Values change without moving the control under the finger. Long names, large text and short screens still fit.
- **Load what is needed.** Heavy parts arrive on demand and leave something useful in place while they do.

Done when each state from step 1 can be produced on screen.

## 4. Prove

Code that reads right is a claim; the running screen is the evidence.

- **Use it like a person,** start to finish: with a mouse, with the keyboard alone, and by touch. Go Back midway, reload, type slowly, click twice, come back later.
- **Widths** (*default*): 360, 390, 768, 1050 and 1440, plus the size the owner really uses, 200 % zoom and a short landscape screen.
- **Look at the screenshots** as a buyer who is hard to please: cut-off words, wrong picture for the choice, stale numbers, text over a busy picture, things that look clickable and are not.
- **Measure what the eye argues about:** sideways scroll, contrast at the worst spot, height jumps while values change, picture pixels against shown pixels.
- **Production conditions:** a production build, slow network, an expired session, and the real host's limits (disk, bundle size, quotas, environment settings).
- **After fixing, walk the whole path again.** Fixes break their neighbours. Turn each bug that code can catch into a test.
- For a large surface, a second pair of eyes that did not build it finds what you no longer see. Follow the tool's approval rules for sub-agents.

Done when every state and every main path was used by hand on the final build, and what was not tested (real phone, another browser, a screen reader) is named.

## Hard lines

- Offers, reviews, counts and deadlines shown are real and can be proven.
- A form says it was sent only when it was stored.
- Personal data stays out of addresses, logs and shared links.

## Next to this skill, where your tool has them

- `ui-visual-audit`: before restyling an existing component.
- `web-design-guidelines`: a detailed review of finished UI code.
