# Command center visual playbook

[[Agent Foundry|Live reference]] · [[Playbooks/Playbooks|All playbooks]]

Use the owner's Product Command Center photo as the layout reference. The photo shows a product workspace with a left-hand vault navigator, a slim command strip, a row of five business-unit briefs, and a wide matrix beside a delivery pulse. The Foundry version uses its own records and labels. [Reference conversation](https://chatgpt.com/c/6b072b24-7908-83ec-985e-29e0d9f3a07d)

## Screen structure

| View | Component | What it lets the reader do |
| --- | --- | --- |
| All views | White command mark, workspace name, and numeric readouts | Scan projects, reviews, runnable agents and decisions. |
| All views | View tabs and search, then workspace shortcuts and record actions | Switch views, find records, or capture work. |
| Command | Launcher tiles with a category, icon, title, purpose and action | Configure a workflow or run it immediately. |
| Command | Run activity with a status pill, evidence, feedback and decisions | Review what ran and take the next action. |
| Portfolio | Briefs above a wide coverage matrix and a narrower operating pulse | Compare the factories, then inspect capability and operational evidence. |

Use a shared monochrome palette. Keep the large white surface for the command mark, selected tab and primary action. Use typography, contrast and whitespace to show hierarchy.

| Token | Use |
| --- | --- |
| Canvas #080808 / panel #141414 / raised surface #1C1C1C | Background, cards and grouped controls. |
| Border #373737 / emphasis #616161 | Rules, card edges and focus-adjacent structure. |
| White #F5F5F5 | Primary actions, selected tab, and states that need a decision. |
| Text #F4F4F4 / secondary #B0B0B0 | Readable foreground and supporting information. |
| Interface sans / monospace | Sans for titles, copy and controls. Mono for category labels, states and compact metadata. |

Write the status in words. Use filled pills for owner decisions and outlined pills for other states. Group feedback input and actions in a single raised panel. A brief shows its scope, headline value, unit and supporting facts in that order. Matrix cells link to their sources when evidence exists.

## Visual QA before handing it back

1. **Compare compositions first.** Open the reference and the current vault side by side. Match area sizes, reading order, and density before adjusting colors or borders.
2. **Check at two widths in Obsidian Reading view.** Check five columns on desktop, three at sidebar width, and two in a narrow pane. Check for clipped controls and horizontal page scroll. Stack the matrix and pulse when space is tight.
3. **Check real interactions.** Open a brief, follow a populated matrix cell, enter the review queue, and open and cancel a new decision. Check that keyboard focus is visible on controls.
4. **Check meaning.** Every value has a unit or label. Use source-backed numbers. Distinguish missing evidence, a blueprint, and a runnable capability. Read the screen at a glance before deciding whether another widget belongs there.
5. **Show the result.** Capture the actual Obsidian layout at its normal working width. If one responsive case differs, identify it when reporting verification.

- governs:: [[Agent Foundry]]
