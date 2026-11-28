~~~dataviewjs
const css = dv.container.ownerDocument.createElement("style");
css.textContent = await dv.app.vault.adapter.read(".obsidian/snippets/agent-foundry.css");
dv.container.appendChild(css);
await dv.view("Foundry/Command center/Views/command-center");
~~~

[[Foundry details|Projects, agents and blockers]] · [[Decision register]] · [[Run log]] · [[Notes/Factory operating model|Operating model]] · [[Capability map/Vault maintenance|Latest verified update]] · [[Capability map/System roadmap|Roadmap guide]]

[[Home]] · [[Foundry/Foundry home|Foundry layer]] · [[Foundry/Vision|Vision]] · [[Knowledge-Factory/4-Knowledge/Knowledge home|My knowledge]]
