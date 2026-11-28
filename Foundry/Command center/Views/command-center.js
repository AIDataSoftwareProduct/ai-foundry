const app = dv.app;
const source = dv.current().file.path;
const container = dv.container;
const root = element(container, "section", "kf-console");
const closed = new Set(["closed", "resolved", "done", "cancelled", "archived", "completed"]);
const taskStatuses = ["ready", "in progress", "blocked", "review", "done"];
const taskStages = ["research", "framing", "planning", "execution", "evaluation", "decision"];
const projectStatuses = ["review needed", "planned", "active", "blocked", "done", "archived"];
const groups = [
  { id: "tasks", folder: "Foundry/Command center/Foundry/Command center/Actions/Tasks", name: "Tasks" },
  { id: "projects", folder: "Foundry/Command center/Projects", name: "Projects" },
  { id: "queue", folder: "Foundry/Command center/Blockers", name: "Review queue" },
  { id: "decisions", folder: "Foundry/Command center/Decisions", name: "Decisions" },
  { id: "agents", folder: "Foundry/Command center/Agents", name: "Agent roster" },
  { id: "runs", folder: "Foundry/Command center/Runs", name: "Runs" },
  { id: "inbox", folder: "Foundry/Command center/Inbox", name: "Inbox" },
];

const records = Object.fromEntries(groups.map(group => [
  group.id,
  dv.pages('"' + group.folder + '"').array()
    .filter(note => group.id !== "inbox" || note.file.path !== "Foundry/Command center/Inbox/Inbox.md")
    .map(note => ({
      path: note.file.path,
      title: note.decision_title || note.display_title || note.file.name,
      status: String(note.status || ""),
      description: String(note.next_action || note.summary || ""),
      date: dateText(note.updated || note.recorded || note.snapshot_date || note.file.cday),
      project: String(note.project || ""),
      stage: String(note.stage || ""),
      checkpoint: String(note.checkpoint || ""),
      id: note.decision_id,
      agent: note.agent,
      scope: note.source_scope,
      maturity: Number(note.maturity) || 0,
      type: group.id,
    }))
    .sort((a, b) => b.date.localeCompare(a.date) || a.title.localeCompare(b.title)),
]));
const taskPriority = new Map(taskStatuses.map((value, index) => [value, index === 1 ? -1 : index]));
const openTasks = records.tasks.filter(record => !isClosed(record)).sort((a, b) =>
  (taskPriority.get(a.status) ?? 9) - (taskPriority.get(b.status) ?? 9)
);
const openQueue = records.queue.filter(record => !isClosed(record));
const liveProjects = records.projects.filter(record => !isClosed(record));
const unreadInbox = records.inbox.filter(record => !isClosed(record));
const agents = [...records.agents].sort((a, b) => b.maturity - a.maturity || a.title.localeCompare(b.title));
const runnable = agents.filter(record => record.maturity >= 2).length;
let selected = container.dataset.kfView || "command";

function element(parent, tag, classes, text) {
  const node = parent.ownerDocument.createElement(tag);
  if (classes) node.className = classes;
  if (text != null) node.textContent = text;
  return parent.appendChild(node);
}

function button(parent, label, action, classes = "kf-button") {
  const control = element(parent, "button", classes, label);
  control.type = "button";
  control.addEventListener("click", action);
  return control;
}

function link(parent, label, path, classes = "") {
  const anchor = element(parent, "a", classes, label);
  anchor.href = path;
  anchor.addEventListener("click", event => {
    event.preventDefault();
    void app.workspace.openLinkText(path, source, event.ctrlKey || event.metaKey);
  });
  return anchor;
}

function status(record) {
  if (record.type === "agents") return record.maturity ? "L" + record.maturity : "unrated";
  if (record.type === "queue") {
    if (isClosed(record)) return record.status;
    return /^approval/i.test(record.status) ? "approval" : "blocker";
  }
  return record.status || (record.type === "inbox" ? "new" : "unclassified");
}

function tone(value) {
  if (/^(blocked|blocker|error|failed)$/i.test(value)) return "bad";
  if (/review|approval|pending|mixed|proposed/i.test(value)) return "warn";
  if (/^(L[2-4]|active|in progress|evaluated|success|passed|ok|accepted|done|resolved)$/i.test(value)) return "good";
  return "muted";
}

function isClosed(record) {
  return closed.has(record.status.toLowerCase());
}

function dateText(value) {
  if (typeof value?.toISODate === "function") return value.toISODate() || "";
  return String(value || "").slice(0, 10);
}

function today() {
  const dates = new Intl.DateTimeFormat("en", {
    timeZone: "Asia/Kolkata", year: "numeric", month: "2-digit", day: "2-digit",
  }).formatToParts();
  return ["year", "month", "day"].map(type => dates.find(part => part.type === type).value).join("-");
}

function badge(parent, value) {
  return element(parent, "span", "kf-badge kf-" + tone(value), value);
}

const header = element(root, "header", "kf-masthead");
element(header, "div", "kf-command-mark", "Command");
const identity = element(header, "div", "kf-identity");
element(identity, "h1", "", "Agent Foundry");
element(identity, "div", "kf-eyebrow", "AI Foundry · Command center");
const freshness = element(identity, "div", "kf-freshness");
freshness.setAttribute("aria-live", "polite");
const verified = link(freshness, "Checking maintenance report…", "Foundry/Command center/Capability map/Vault maintenance");
const watchMark = element(freshness, "span", "kf-freshness-watch");

async function showFreshness() {
  if (!root.isConnected) return;
  const format = new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false,
  });
  try {
    const report = await app.vault.adapter.stat("Foundry/Command center/Capability map/Vault maintenance.md");
    const label = report?.mtime ? "Verified " + format.format(report.mtime) : "No verified report yet";
    if (verified.textContent !== label) verified.textContent = label;
    if (report?.mtime) verified.title = "Open the latest verified maintenance report (IST)";
  } catch (error) {
    verified.textContent = "Maintenance report unavailable";
  }
  let watchText = "Watch status unavailable";
  try {
    const load = globalThis.require;
    if (typeof load === "function" && typeof app.vault.adapter.getBasePath === "function") {
      const path = load("node:path").join(app.vault.adapter.getBasePath(), "Agent-Factory", "runtimes", "Agent-Lab",
        "data", "maintenance-watch.json");
      const status = JSON.parse(await load("node:fs").promises.readFile(path, "utf8"));
      const last = Date.parse(status.last_checked);
      if (Number.isFinite(last)) {
        const age = Date.now() - last;
        watchText = age < 100000 ? "Watch active" : "Watch last checked " + format.format(last);
        if (age < 100000) watchMark.title = "Last check " + format.format(last) + " IST";
      }
    }
  } catch (error) {
    watchText = "Watch status unavailable";
  }
  if (watchMark.textContent !== watchText) watchMark.textContent = watchText;
  if (root.isConnected) setTimeout(showFreshness, 7000);
}
void showFreshness();

const readout = element(header, "div", "kf-readout");
readoutItem("Projects", records.projects.length, "projects");
readoutItem("Review", openQueue.length, "queue");
readoutItem("Runnable", runnable, "agents");
readoutItem("Decisions", records.decisions.length, "decisions");

const toolbar = element(root, "div", "kf-toolbar");
const navigation = element(toolbar, "nav", "kf-nav");
navigation.setAttribute("aria-label", "Foundry views");
const tabs = new Map([
  ["command", button(navigation, "Command", () => navigate("command"), "kf-tab")],
  ["overview", button(navigation, "Portfolio", () => navigate("overview"), "kf-tab")],
  ["workbench", button(navigation, "Workbench", () => navigate("workbench"), "kf-tab")],
  ["roadmap", button(navigation, "Roadmap", () => navigate("roadmap"), "kf-tab")],
  ["system", button(navigation, "System", () => navigate("system"), "kf-tab")],
  ...groups.filter(group => group.id !== "tasks").map(group => [
    group.id, button(navigation, group.name, () => navigate(group.id), "kf-tab"),
  ]),
]);
const search = element(toolbar, "input", "kf-search");
search.type = "search";
search.placeholder = "Search records…";
search.setAttribute("aria-label", "Search records");
search.value = container.dataset.kfQuery || "";
search.addEventListener("input", () => {
  container.dataset.kfQuery = search.value;
  render();
});
const workspace = element(root, "nav", "kf-workspace");
workspace.setAttribute("aria-label", "Knowledge Factory folders");
for (const [label, path] of [
  ["Discovery", "Foundry/Command center/Discovery/Discovery"], ["Knowledge", "Foundry/Command center/Knowledge/Knowledge"],
  ["Playbooks", "Foundry/Command center/Playbooks/Playbooks"], ["Actions", "Foundry/Command center/Actions/Actions"],
  ["AI Foundry", "Foundry/Command center/Capability map/AI Foundry"], ["Context Graph", "Foundry/Command center/Context Graph/Context Graph"],
  ["Workspace folders", "Foundry/Command center/Notes/Workspace directory"],
]) link(workspace, label, path);
const actions = element(workspace, "div", "kf-action-group");
button(actions, "+ Task", () => showCapture("Task"), "kf-button kf-primary");
button(actions, "+ Decision", () => showCapture("Decision"), "kf-button");
button(actions, "+ New record", () => showCapture(), "kf-button");
const content = element(root, "main", "kf-content");
render();

function navigate(id) {
  selected = id;
  container.dataset.kfView = id;
  container.dataset.kfQuery = "";
  search.value = "";
  render();
}

function render() {
  content.replaceChildren();
  const query = search.value.trim().toLowerCase();
  for (const [id, tab] of tabs) tab.setAttribute("aria-pressed", String(id === selected));
  if (selected === "command" && !query) {
    renderCommand();
    return;
  }
  if (selected === "overview" && !query) {
    renderOverview();
    return;
  }

  if (selected === "workbench" && !query) {
    renderWorkbench();
    return;
  }
  if (selected === "system" && !query) {
    renderSystem();
    return;
  }
  if (selected === "roadmap") {
    renderRoadmap(query);
    return;
  }
  const matchingGroups = selected === "workbench" ? groups.filter(group => group.id === "tasks")
    : ["overview", "system", "command"].includes(selected) ? groups : groups.filter(group => group.id === selected);
  for (const group of matchingGroups) {
    const rows = (group.id === "agents" ? agents : records[group.id]).filter(record =>
      [record.title, record.status, status(record), record.description, record.id, record.agent,
       record.project, record.stage, record.checkpoint]
        .some(value => String(value || "").toLowerCase().includes(query))
    );
    if (!rows.length && matchingGroups.length > 1) continue;
    const panel = section(content, group.name, rows.length + (rows.length === 1 ? " record" : " records"));
    recordList(panel, rows, { expanded: true, empty: query ? "No matching records." : "No records yet." });
  }
  if (!content.childElementCount) element(content, "p", "kf-empty", "No records match your search.");
}

function readoutItem(label, value, target) {
  const control = button(readout, "", () => navigate(target), "kf-readout-item");
  element(control, "span", "", label);
  element(control, "strong", "", value);
}

function renderOverview() {
  const today = element(content, "div", "kf-home-row");
  const resume = element(today, "section", "kf-panel kf-home-task");
  const caption = element(resume, "div", "kf-home-label");
  element(caption, "h2", "", "Continue work");
  button(caption, "Workbench ↗", () => navigate("workbench"), "kf-jump");
  const next = openTasks.find(record => ["in progress", "ready"].includes(record.status));
  if (next) recordList(resume, [next]);
  else element(resume, "p", "kf-empty", "No ready or in-progress tasks.");
  const triage = element(today, "section", "kf-panel kf-home-triage");
  element(triage, "h2", "", "Needs attention");
  const actions = element(triage, "div", "kf-home-actions");
  button(actions, openQueue.length + " review items ↗", () => navigate("queue"), "kf-button");
  button(actions, unreadInbox.length + " inbox notes ↗", () => navigate("inbox"), "kf-button");
  button(actions, "System ↗", () => navigate("system"), "kf-button");

  const graph = dv.page("Foundry/Command center/Context Graph/Index status");
  const domains = dv.pages('"Foundry/Command center/Capability map/Domains"').array()
    .sort((left, right) => left.file.name.localeCompare(right.file.name));
  const knowledge = dv.pages('"Foundry/Command center/Knowledge"').array().length;
  const playbooks = dv.pages('"Foundry/Command center/Playbooks"').array().filter(note => note.file.outlinks.length && note.file.path !== "Foundry/Command center/Playbooks/Playbooks.md").length;
  const coverage = dv.page("Foundry/Command center/Capability map/Vault maintenance");
  let verifiedAreas = [];
  try {
    verifiedAreas = JSON.parse(String(coverage?.coverage_json || "[]"));
  } catch (error) {
    verifiedAreas = [];
  }
  const areas = verifiedAreas.map(area => ({
    ...area, families: area.families.map(path => dv.page(path)).filter(Boolean),
    experts: area.experts.map(path => dv.page(path)).filter(Boolean),
  }));
  const data = areas.find(area => area.name === "Data");
  const imported = records.decisions.filter(record => ["current", "historical"].includes(record.scope)).length;
  const briefs = element(content, "div", "kf-briefs");
  brief(briefs, {
    title: "Knowledge", subtitle: "Discovery & synthesis",
    total: knowledge, unit: "knowledge notes", target: "Foundry/Command center/Knowledge/Knowledge",
    facts: [["Playbooks", playbooks], ["Context nodes", graph?.graph_nodes ?? "—"],
            ["Graph links", graph?.graph_links ?? "—"]],
  });
  brief(briefs, {
    title: "Software", subtitle: "Project delivery",
    total: records.projects.length, unit: "project records", target: "projects",
    facts: [["Open", liveProjects.length], ["Active", liveProjects.filter(row => row.status === "active").length],
            ["Needs review", liveProjects.filter(row => row.status === "review needed").length]],
  });
  brief(briefs, {
    title: "Data", subtitle: "Engineering & analytics",
    total: data?.families.length ?? "—", unit: "capability families", target: data?.path || "Foundry/Command center/Capability map/Domain capabilities",
    facts: [["Engineering", domains.find(row => row.file.name === "Data Engineering")?.status || "—"],
            ["Analytics & BI", domains.find(row => row.file.name === "Analytics and BI")?.status || "—"],
            ["Local vectors", graph?.semantic_vectors ?? "—"]],
  });
  brief(briefs, {
    title: "Decisions", subtitle: "Choice & evidence",
    total: records.decisions.length, unit: "decision records", target: "decisions",
    facts: [["Repo imports", imported], ["Vault records", records.decisions.length - imported],
            ["Latest", records.decisions[0]?.date || "—"]],
  });
  brief(briefs, {
    title: "AI Foundry", subtitle: "Agents & capabilities",
    total: agents.length, unit: "agent records", target: "Foundry/Command center/Capability map/AI Foundry",
    facts: [["Runnable", runnable], ["Agent blueprints", agents.filter(row => row.maturity === 1).length],
            ["Domain briefs", domains.length]],
  });

  const lower = element(content, "div", "kf-operating");
  capabilityMatrix(lower, areas, graph);
  operatingPulse(lower);
  element(content, "h2", "kf-secondary-heading", "Activity and review");
  const grid = element(content, "div", "kf-grid");
  const projects = instrument(grid, "Project index", "projects", records.projects.length + " tracked", "Open projects");
  compactRows(projects, liveProjects.slice(0, 4), record => record.status === "review needed" ? "review" : status(record), "No open projects.");

  const queue = instrument(grid, "Review queue", "queue", openQueue.length + " open", "Review items");
  compactRows(queue, openQueue.slice(0, 3), record => status(record), "Queue is clear.", record => record.description);

  const decisions = instrument(grid, "Decision register", "decisions", records.decisions.length + " records", "Browse decisions");
  decisions.classList.add("kf-decision-feed");
  compactRows(decisions, records.decisions.slice(0, 3), record => record.date.slice(5), "No decisions recorded.", record => record.id);

  const roster = instrument(grid, "Agent roster", "agents", runnable + " runnable", "Agent records");
  compactRows(roster, agents.slice(0, 4), record => status(record), "No agents recorded.");

  const delivery = instrument(grid, "Project status", "projects", "", "Update project status");
  for (const [label, value] of [
    ["Needs review", "review needed"], ["Planned", "planned"], ["Active", "active"],
    ["Blocked", "blocked"], ["Done", "done"], ["Archived", "archived"],
  ]) {
    const count = records.projects.filter(record => record.status.toLowerCase() === value).length;
    countRow(delivery, label, count, count ? tone(value) : "muted");
  }

  const activity = instrument(grid, "Run log", "runs", records.runs.length + " logged", "Open run log");
  compactRows(activity, records.runs.slice(0, 3), record => status(record), "No runs logged.", record => [record.agent, record.date].filter(Boolean).join(" · "));

  const evaluations = instrument(grid, "Evaluations", "runs", "", "Review run evidence");
  const scoredRuns = records.runs.flatMap(record => {
    const score = record.description.match(/^([0-9]+\/[0-9]+)\b/);
    return score ? [{ ...record, title: record.agent || record.title, score: score[1] }] : [];
  });
  const retrieval = agents.find(agent => agent.title.toLowerCase() === "librarian");
  const retrievalScore = retrieval?.description.match(/to ([0-9]+\/[0-9]+)\b/);
  if (retrievalScore) scoredRuns.push({ ...retrieval, score: retrievalScore[1] });
  if (!scoredRuns.length) element(evaluations, "p", "kf-empty", "No scored evaluations recorded.");
  for (const record of scoredRuns.slice(0, 4)) {
    const row = element(evaluations, "div", "kf-data-line kf-eval-row");
    link(row, record.title, record.path, "kf-record-link");
    element(row, "strong", "kf-score", record.score);
  }

  const inbox = instrument(grid, "Inbox", "inbox", unreadInbox.length + " open", "Triage inbox");
  compactRows(inbox, unreadInbox.slice(0, 2), record => status(record), "Inbox is clear.", record => record.description);
  button(inbox, "+ Capture", () => showCapture("Inbox note"), "kf-button kf-capture");

  const footer = element(content, "footer", "kf-source");
  element(footer, "span", "", "SOURCE / VAULT NOTES");
  if (imported) element(footer, "span", "", imported + " REPO DECISIONS IMPORTED");
  link(footer, "FACTORY AUDIT ↗", "Foundry/Command center/Capability map/Latest factory audit");
  link(footer, "VISUAL PLAYBOOK ↗", "Foundry/Command center/Playbooks/Command center visual playbook");
  link(footer, "OPERATING MODEL ↗", "Foundry/Command center/Notes/Factory operating model");
}

function controlRequest(action, id = "", payload = {}) {
  const supported = ["status", "submit", "launch", "comment", "approve", "accept", "revise", "rerun", "reject",
    "roadmap-add", "roadmap-edit", "roadmap-research", "roadmap-plan", "roadmap-approve", "roadmap-revise"];
  if (!supported.includes(action)) throw new Error("Unsupported controller action.");
  const load = globalThis.require;
  if (typeof load !== "function" || typeof app.vault.adapter.getBasePath !== "function") {
    throw new Error("The controller requires the desktop Obsidian app and a local vault.");
  }
  const paths = load("node:path");
  const directory = app.vault.adapter.getBasePath();  // Factory root
  const script = paths.join(directory, "Agent-Factory", "runtimes", "Agent-Lab", "foundry_control.py");
  return new Promise((resolve, reject) => {
    const child = load("node:child_process").execFile(
      "python", ["-X", "utf8", script, action, id], {cwd: directory, windowsHide: true, timeout: 360000, maxBuffer: 6 * 1024 * 1024},
      (error, output, stderr) => {
        try {
          const reply = JSON.parse(output);
          if (reply.error) reject(new Error(reply.error));
          else if (error) reject(new Error(stderr || error.message));
          else resolve(reply);
        } catch (parseError) {
          reject(new Error(stderr || error?.message || "The controller returned an unreadable response."));
        }
      }
    );
    child.stdin.on("error", () => {});
    child.stdin.end(JSON.stringify(payload));
  });
}

function renderCommand() {
  const command = element(content, "section", "kf-control");
  const bar = element(command, "header", "kf-control-heading");
  const identity = element(bar, "div");
  element(identity, "h2", "", "Launch work");
  const actions = element(bar, "div", "kf-control-actions");
  const watchStatus = element(actions, "span", "kf-job-state");
  const notice = element(command, "p", "kf-control-notice");
  notice.setAttribute("role", "status");
  const tiles = element(command, "div", "kf-launch-grid");
  const activity = element(command, "section", "kf-control-activity");
  const heading = element(activity, "header", "kf-control-heading kf-control-secondary");
  const activityTitle = element(heading, "div", "kf-activity-title");
  element(activityTitle, "h2", "", "Run activity");
  const activityCounts = element(activityTitle, "span", "kf-activity-counts");
  const results = element(activity, "div", "kf-control-list");
  const drafts = new Map();
  let previous = "";
  let workflowRevision = "";
  let operations = 0;
  let statusPending = false;

  async function refresh() {
    if (statusPending || !command.isConnected) return;
    statusPending = true;
    try {
      const state = await controlRequest("status");
      const workflowFingerprint = JSON.stringify([state.workflows, state.workflow_issues]);
      if (workflowFingerprint !== workflowRevision) {
        workflowRevision = workflowFingerprint;
        renderLaunchers(state.workflows, state.workflow_issues);
      }
      const health = state.maintenance;
      watchStatus.textContent = health?.watching ? "Vault watch active" : "Manual trigger";
      const fingerprint = JSON.stringify(state.jobs);
      if (command.isConnected && fingerprint !== previous) {
        previous = fingerprint;
        const count = status => state.jobs.filter(job => job.state === status).length;
        activityCounts.textContent = [
          [count("running"), "running"],
          [count("approval"), "awaiting approval"],
          [count("review"), "to review"],
        ].filter(([amount]) => amount).map(([amount, label]) => amount + " " + label).join(" · ");
        renderJobs(results, state.jobs, perform, drafts);
      }
      if (!operations && notice.dataset.connectionError) {
        notice.textContent = "";
        delete notice.dataset.connectionError;
      }
    } catch (error) {
      notice.textContent = error.message;
      notice.dataset.connectionError = "true";
    } finally {
      statusPending = false;
    }
  }

  async function perform(action, id, payload) {
    operations++;
    notice.textContent = ["launch", "approve", "rerun"].includes(action)
      ? "Workflow started. Results will appear in Run activity." : "Saving…";
    try {
      await controlRequest(action, id, payload);
      if (id) drafts.delete(id);
      notice.textContent = "";
    } catch (error) {
      notice.textContent = error.message;
    } finally {
      operations--;
      await refresh();
    }
  }

  function request(capability, title, prompt, fixedText) {
    if (fixedText) {
      void perform("launch", "", {capability, text: fixedText});
      return;
    }
    const editor = dialog(title);
    const question = field(editor.fields, prompt);
    question.required = true;
    editor.save.textContent = "Run workflow";
    editor.open(async () => {
      const text = question.value.trim();
      if (!text) throw new Error("Enter a value.");
      return () => perform("launch", "", {capability, text});
    });
  }

  function renderLaunchers(workflows, issues) {
    tiles.replaceChildren();
    for (const workflow of workflows) {
      const {key, title, kind, description, prompt, objective} = workflow;
      const tile = button(tiles, "", () => request(key, title, prompt, objective), "kf-launch");
      tile.dataset.capability = key;
      const meta = element(tile, "span", "kf-launch-meta");
      element(meta, "span", "kf-launch-icon").setAttribute("aria-hidden", "true");
      element(meta, "span", "kf-eyebrow", kind);
      element(tile, "strong", "kf-launch-title", title);
      element(tile, "span", "kf-launch-desc", description);
      const action = element(tile, "span", "kf-launch-action");
      element(action, "span", "", objective ? "Run now" : "Configure");
      element(action, "span", "kf-launch-arrow", "↗").setAttribute("aria-hidden", "true");
    }
    if (issues.length) {
      const problems = element(tiles, "div", "kf-job-scope");
      element(problems, "strong", "", "Workflow records need review");
      for (const issue of issues) element(problems, "p", "", issue);
    }
  }
  button(actions, "System ↗", () => navigate("system"), "kf-button");
  button(heading, "Refresh", () => refresh(), "kf-button");
  void refresh();
  async function poll() {
    if (!command.isConnected) return;
    await refresh();
    if (command.isConnected) setTimeout(poll, operations ? 1800 : 7000);
  }
  setTimeout(poll, 2500);
}

function renderJobs(parent, jobs, perform, drafts) {
  parent.replaceChildren();
  if (!jobs.length) element(parent, "p", "kf-empty", "No requests yet.");
  const labels = {approval: "Awaiting approval", running: "Running", review: "Result to review",
    accepted: "Accepted", rejected: "Rejected", completed: "Completed"};
  for (const job of jobs) {
    const card = element(parent, "article", "kf-job kf-job-" + job.state);
    const head = element(card, "header", "kf-job-head");
    element(head, "span", "kf-job-state", labels[job.state] || job.state);
    element(head, "span", "kf-job-reference", job.title + " · " + job.id + (job.iteration ? " · Iteration " + job.iteration : ""));
    element(card, "h3", "", job.question);
    if (job.state === "approval") element(card, "p", "kf-job-scope", job.scope);
    if (job.result) {
      element(card, "p", "kf-job-summary", job.result.summary);
      if (job.result.reported) element(card, "p", "kf-caption", "Reported by the harness · owner review required");
      if (job.result.artifact) link(card, "Open evidence ↗", job.result.artifact, "kf-panel-action");
      if (job.result.trace?.startsWith("file:")) {
        const trace = element(card, "a", "kf-panel-action external-link", "Open local trace ↗");
        trace.href = job.result.trace;
      }
      if (job.result.brief) element(card, "pre", "kf-job-brief", job.result.brief);
      if (job.result.evidence?.length) {
        const details = element(card, "details", "kf-job-history");
        element(details, "summary", "", "Sources used");
        for (const entry of job.result.evidence) {
          const row = element(details, "div", "kf-job-scope");
          const label = entry.reference + " · " + entry.title;
          if (!entry.source.includes(":") && entry.source.endsWith(".md")) {
            link(row, label, entry.source, "kf-panel-action");
          } else {
            element(row, "strong", "", label);
            element(row, "span", "", " · " + entry.source);
          }
          element(row, "div", "", entry.excerpt);
        }
      }
      if (job.result.steps?.length) {
        const details = element(card, "details", "kf-job-history");
        element(details, "summary", "", "Run output");
        for (const step of job.result.steps) element(details, "pre", "kf-job-brief", step.step + " · exit " + step.exit_code + "\n" + step.output);
      }
    }
    const history = element(card, "details", "kf-job-history");
    element(history, "summary", "", "Decision and comment history");
    for (const event of job.events) {
      element(history, "p", "kf-job-scope", event.action + " · " + new Date(event.recorded).toLocaleString("en-IN", {timeZone:"Asia/Kolkata"}) + (event.note ? " · " + event.note : ""));
    }
    if (["approval", "review"].includes(job.state)) {
      const feedback = element(card, "div", "kf-feedback");
      const field = element(feedback, "label", "kf-field");
      element(field, "span", "kf-feedback-label", "Feedback or decision rationale");
      const note = element(field, "textarea", "kf-input kf-job-note");
      note.rows = 2;
      note.value = drafts.get(job.id) || "";
      note.addEventListener("input", () => drafts.set(job.id, note.value));
      note.setAttribute("aria-label", "Comment for " + job.question);
      const controls = element(feedback, "div", "kf-control-actions");
      const run = action => {
        for (const control of controls.querySelectorAll("button")) control.disabled = true;
        Promise.resolve(perform(action, job.id, {text: note.value})).finally(() => {
          for (const control of controls.querySelectorAll("button")) control.disabled = false;
        });
      };
      if (job.state === "approval") button(controls, "Approve & run", () => run("approve"), "kf-button kf-primary");
      if (job.state === "review" && job.result?.ok) button(controls, "Accept & log decision", () => run("accept"), "kf-button kf-primary");
      if (job.state === "review") button(controls, "Rerun with feedback", () => run("rerun"), "kf-button");
      button(controls, "Comment", () => run("comment"), "kf-button");
      button(controls, "Reject & log decision", () => run("reject"), "kf-button");
    }
  }
}

function renderRoadmap(query) {
  const panel = element(content, "section", "kf-roadmap");
  const head = element(panel, "header", "kf-control-heading");
  element(head, "h2", "", "System roadmap");
  const controls = element(head, "div", "kf-control-actions");
  const message = element(panel, "p", "kf-control-notice");
  message.setAttribute("role", "status");
  const list = element(panel, "div", "kf-control-list");
  let known = "";
  let pendingRead = false;
  let busy = 0;

  async function refresh() {
    if (pendingRead || !panel.isConnected) return;
    pendingRead = true;
    try {
      const state = await controlRequest("status");
      if (!panel.isConnected) return;
      const encoded = JSON.stringify(state.roadmap);
      if (encoded === known) return;
      const open = new Set(Array.from(list.querySelectorAll("details[open]"), entry => entry.dataset.roadmapDetail));
      known = encoded;
      list.replaceChildren();
      const matching = state.roadmap.filter(item =>
        [item.id, item.title, item.phase, item.capability, item.current, item.planned, item.future]
          .some(value => value.toLowerCase().includes(query))
      );
      if (!matching.length) element(list, "p", "kf-empty", "No matching roadmap items.");
      for (const item of matching) renderRoadmapItem(list, item, perform);
      for (const detail of list.querySelectorAll("details")) detail.open = open.has(detail.dataset.roadmapDetail);
    } catch (error) {
      message.textContent = error.message;
    } finally {
      pendingRead = false;
    }
  }

  async function perform(action, item, payload) {
    busy++;
    message.textContent = action === "roadmap-research" ? "Agent Lab is gathering evidence…" : "Saving roadmap revision…";
    try {
      await controlRequest(action, item?.id || "", {...payload, revision: item?.revision});
      message.textContent = "";
    } catch (error) {
      message.textContent = error.message;
    } finally {
      busy--;
      await refresh();
    }
  }

  button(controls, "Refresh", () => refresh());
  button(controls, "+ Idea", () => editRoadmapIdea(null, perform), "kf-button kf-primary");
  void refresh();
  async function poll() {
    if (!panel.isConnected) return;
    await refresh();
    if (panel.isConnected) setTimeout(poll, busy ? 2000 : 8000);
  }
  setTimeout(poll, 2500);
}

function researchDetails(parent, item, run) {
  const details = element(parent, "details", "kf-job-history");
  details.dataset.roadmapDetail = item.id + "-" + run.id;
  element(details, "summary", "", "Research " + run.id + " · " + run.state);
  if (run.summary) element(details, "p", "kf-job-scope", run.summary);
  if (run.brief) element(details, "pre", "kf-job-brief", run.brief);
  for (const source of run.evidence) {
    const row = element(details, "div", "kf-row");
    const title = source.reference + " · " + source.title;
    if (!source.source.includes(":") && source.source.endsWith(".md")) {
      link(row, title, source.source, "kf-panel-action");
    } else {
      element(row, "strong", "", title);
      element(row, "div", "kf-caption", source.source);
    }
    element(row, "div", "kf-description", source.excerpt);
  }
}

function renderRoadmapItem(parent, item, perform) {
  const card = element(parent, "article", "kf-job kf-roadmap-item");
  const meta = element(card, "div", "kf-job-head");
  element(meta, "span", "kf-job-state", item.phase);
  element(meta, "span", "kf-job-reference", item.id + " · Revision " + item.revision);
  link(meta, item.capability.split("/").at(-1), item.capability, "kf-panel-action");
  element(card, "h3", "", item.title);
  const states = element(card, "dl", "kf-roadmap-states");
  for (const [label, key] of [["Current state", "current"], ["Planned outcome", "planned"], ["Future capability", "future"]]) {
    const cell = element(states, "div");
    element(cell, "dt", "", label);
    element(cell, "dd", "", item[key]);
  }
  if (dv.page(item.source)) link(card, "Discovery source ↗", item.source, "kf-panel-action");
  else element(card, "p", "kf-caption", "Source: " + item.source);

  const actions = element(card, "div", "kf-control-actions");
  const running = item.research_runs.some(run => run.state === "running");
  const research = button(actions, running ? "Research running" : "Run research", () =>
    perform("roadmap-research", item, {}), "kf-button kf-primary");
  research.disabled = running;
  copyButton(actions, item.phase === "development ready" ? "Copy implementation handoff" : "Copy planning brief",
    roadmapBrief(item));
  button(actions, item.plan ? "Revise plan" : "Save plan", () => editRoadmapPlan(item, perform));
  button(actions, "Edit idea", () => editRoadmapIdea(item, perform));
  if (item.phase === "plan review") {
    button(actions, "Review plan", () => reviewRoadmapPlan(item, perform));
  }
  if (item.plan) renderRoadmapPlan(card, item);
  for (const run of item.research_runs) researchDetails(card, item, run);
  const history = element(card, "details", "kf-job-history");
  history.dataset.roadmapDetail = item.id + "-history";
  element(history, "summary", "", "Revision history");
  for (const event of item.history) {
    const date = new Date(event.recorded).toLocaleString("en-IN", {timeZone: "Asia/Kolkata"});
    const entry = element(history, "div", "kf-row");
    element(entry, "p", "kf-job-scope", "Revision " + event.revision + " · " + date + " · " + event.action +
      (event.note ? " · " + event.note : ""));
    for (const [label, change] of Object.entries(event.changes || {})) {
      element(entry, "strong", "", label);
      element(entry, "p", "kf-caption", "Before · " + change.before);
      element(entry, "p", "kf-description", "After · " + change.after);
    }
  }
}

function renderRoadmapPlan(parent, item) {
  const details = element(parent, "details", "kf-job-history");
  details.dataset.roadmapDetail = item.id + "-plan";
  element(details, "summary", "", "Implementation plan");
  const plan = item.plan;
  element(details, "p", "kf-job-scope", plan.outcome);
  for (const [label, key] of [["Evidence", "evidence"], ["Files", "files"], ["Implementation steps", "steps"], ["Acceptance checks", "acceptance"]]) {
    element(details, "strong", "", label);
    const list = element(details, "ul");
    for (const entry of plan[key]) element(list, "li", "", entry);
  }
  element(details, "p", "kf-job-scope", "Rollback: " + plan.rollback);
  if (plan.artifact) {
    const load = globalThis.require;
    const artifact = plan.artifact.replace(/^1-Projects\/Agent-Lab\//, "Agent-Factory/runtimes/Agent-Lab/");
    if (/^Agent-Factory\/runtimes\/Agent-Lab\/roadmap\/[A-Z0-9-]+\.md$/i.test(artifact) &&
        typeof load === "function" && typeof app.vault.adapter.getBasePath === "function") {
      const path = load("node:path").join(app.vault.adapter.getBasePath(), artifact);
      element(details, "a", "kf-panel-action external-link", "Open implementation plan ↗").href =
        load("node:url").pathToFileURL(path).href;
    } else {
      element(details, "p", "kf-caption", "Plan file: " + plan.artifact);
    }
  }
}

function roadmapBrief(item) {
  const notes = [
    item.id + " · " + item.title,
    "Roadmap revision: " + item.revision + " · " + item.phase,
    "Capability: " + item.capability,
    "Current: " + item.current, "Planned: " + item.planned, "Future: " + item.future,
    "Research question: " + item.question, "Discovery source: " + item.source,
  ];
  for (const run of item.research_runs) {
    notes.push("Research " + run.id + " · " + run.state + " · " + run.summary);
    if (run.brief) notes.push(run.brief);
    for (const source of run.evidence) notes.push(source.source + "\n" + source.excerpt);
  }
  if (item.plan) {
    notes.push("Outcome: " + item.plan.outcome, "Rollback: " + item.plan.rollback);
    for (const [name, key] of [["Evidence", "evidence"], ["Files", "files"], ["Steps", "steps"], ["Checks", "acceptance"]]) {
      notes.push(name + ":\n- " + item.plan[key].join("\n- "));
    }
    if (item.plan.artifact) notes.push("Plan file: " + item.plan.artifact);
  }
  if (item.phase !== "development ready") {
    notes.push("Prepare or revise the plan for owner review before implementation.");
  }
  return notes.join("\n\n");
}

function multiline(parent, label, value = "") {
  const wrapper = element(parent, "label", "kf-field");
  element(wrapper, "span", "", label);
  const control = element(wrapper, "textarea", "kf-input");
  control.rows = 3;
  control.value = value;
  return control;
}

function editRoadmapIdea(item, perform) {
  const editor = dialog(item ? "Edit roadmap idea" : "New roadmap idea");
  const options = dv.pages('"Foundry/Command center/Capability map/Capabilities"').array().map(note => note.file.path.replace(/\.md$/, "")).sort();
  const inputs = {
    title: field(editor.fields, "Title", null, item?.title || ""),
    capability: field(editor.fields, "Ontology capability", options, item?.capability || options[0]),
    current: multiline(editor.fields, "Current state", item?.current),
    planned: multiline(editor.fields, "Planned outcome", item?.planned),
    future: multiline(editor.fields, "Future capability", item?.future),
    question: field(editor.fields, "Research question", null, item?.question || ""),
    source: field(editor.fields, "Discovery source", null, item?.source || ""),
  };
  for (const input of Object.values(inputs)) input.required = true;
  editor.open(async () => () => perform(item ? "roadmap-edit" : "roadmap-add", item,
    Object.fromEntries(Object.entries(inputs).map(([key, value]) => [key, value.value]))));
}

function editRoadmapPlan(item, perform) {
  const editor = dialog("Implementation plan");
  const saved = item.plan || {};
  const latest = item.research_runs[0]?.evidence || [];
  const fields = {
    outcome: multiline(editor.fields, "Measurable outcome", saved.outcome || item.planned),
    evidence: multiline(editor.fields, "Evidence, one source per line", (saved.evidence || latest.map(row => row.source)).join("\n")),
    files: multiline(editor.fields, "Affected files, one per line", saved.files?.join("\n")),
    steps: multiline(editor.fields, "Implementation steps, one per line", saved.steps?.join("\n")),
    acceptance: multiline(editor.fields, "Acceptance checks, one per line", saved.acceptance?.join("\n")),
    rollback: multiline(editor.fields, "Rollback", saved.rollback),
    artifact: field(editor.fields, "Plan file or link (optional)", null, saved.artifact || ""),
  };
  for (const [key, input] of Object.entries(fields)) input.required = key !== "artifact";
  editor.save.textContent = "Submit for review";
  editor.open(async () => {
    const data = Object.fromEntries(Object.entries(fields).map(([key, control]) => [key, control.value]));
    for (const key of ["evidence", "files", "steps", "acceptance"]) data[key] = data[key].split(/\r?\n/);
    return () => perform("roadmap-plan", item, data);
  });
}

function reviewRoadmapPlan(item, perform) {
  const editor = dialog("Review " + item.id);
  const choice = field(editor.fields, "Decision", ["Approve framing and plan", "Request changes"], "Approve framing and plan");
  const rationale = multiline(editor.fields, "Rationale");
  rationale.required = true;
  editor.open(async () => () => perform(choice.value.startsWith("Approve") ? "roadmap-approve" : "roadmap-revise",
    item, {note: rationale.value}));
}

function renderWorkbench() {
  const focus = section(content, "Task queue", openTasks.length + " open");
  recordList(focus, openTasks, { expanded: true, empty: "No open tasks. Use + Task to capture your next action." });
  const columns = element(content, "div", "kf-home-row");
  const review = section(columns, "Review queue", "queue");
  recordList(review, openQueue.slice(0, 5), { expanded: true, empty: "All caught up." });
  const inbox = section(columns, "Vault inbox", "inbox");
  recordList(inbox, unreadInbox.slice(0, 5), { expanded: true, empty: "Inbox is clear." });
  const finished = records.tasks.filter(isClosed);
  if (finished.length) {
    const history = section(content, "Completed and closed", finished.length + " records");
    recordList(history, finished, { expanded: true });
  }
}

function renderSystem() {
  const columns = element(content, "div", "kf-home-row");
  const sources = section(columns, "Workspace", "Local sources");
  const workspaceLinks = [
    ["Six workspace buckets", "Foundry/Command center/Notes/Workspace directory", "Inbox, Projects, Areas, Resources, Agent OS and Archive."],
    ["Agent OS", "Foundry/Command center/Capability map/AI Foundry", "Roster, lifecycle and capability ontology."],
    ["Factory operating model", "Foundry/Command center/Notes/Factory operating model", "Storage, decision and review conventions."],
    ["Visual playbook", "Foundry/Command center/Playbooks/Command center visual playbook", "Layout and visual verification."],
  ];
  for (const [label, path, description] of workspaceLinks) {
    const row = element(sources, "div", "kf-row");
    link(row, label, path, "kf-record-link");
    element(row, "div", "kf-description", description);
  }

  const health = section(columns, "Evidence and maintenance", "Latest saved results");
  const graph = dv.page("Foundry/Command center/Context Graph/Index status");
  const audit = dv.page("Foundry/Command center/Capability map/Latest factory audit");
  for (const [label, path, reading] of [
    ["Context index", "Foundry/Command center/Context Graph/Index status", graph?.graph_nodes == null ? "No report" :
      graph.graph_nodes + " nodes · " + graph.graph_links + " links · " + graph.semantic_vectors + " vectors"],
    ["Factory audit", "Foundry/Command center/Capability map/Latest factory audit", audit?.audit_passed == null ? "No report" :
      audit.audit_passed + " passed · " + audit.audit_findings + " findings"],
    ["Decision register", "Decision register", records.decisions.length + " decisions in the vault"],
    ["Run log", "Run log", records.runs.length + " recorded runs"],
  ]) {
    const row = element(health, "div", "kf-row");
    link(row, label, path, "kf-record-link");
    element(row, "div", "kf-description", reading);
  }
  const maintenance = section(content, "Maintenance commands", "Run from the Factory root");
  for (const [label, command] of [
    ["Refresh context and decisions", 'python Software-Factory/vault-tools/context_index.py refresh --model nomic-embed-text'],
    ["Check context lineage", 'python Software-Factory/vault-tools/context_index.py check'],
    ["Run factory audit", 'python Software-Factory/vault-tools/factory_audit.py --model nomic-embed-text --label workbench'],
  ]) {
    const row = element(maintenance, "div", "kf-row");
    const line = element(row, "div", "kf-row-head");
    element(line, "strong", "kf-record-link", label);
    copyButton(line, "Copy command", command);
    element(row, "code", "kf-command-text", command);
  }
}

function copyButton(parent, label, text) {
  const control = button(parent, label, async () => {
    try {
      await parent.ownerDocument.defaultView.navigator.clipboard.writeText(text);
      control.textContent = "Copied";
    } catch {
      control.textContent = "Clipboard unavailable";
    }
  }, "kf-jump");
  control.setAttribute("aria-live", "polite");
}

function taskHandoff(record) {
  return [
    "# " + record.title,
    "Task record: " + record.path,
    "Project: " + (record.project || "Unassigned"),
    "Status: " + status(record),
    "Stage: " + (record.stage || "Unspecified"),
    "Next action: " + (record.description || "Review the task record."),
    "Checkpoint: " + (record.checkpoint || "No checkpoint saved."),
    "Open the task record for the outcome, acceptance checks, and linked evidence.",
  ].join("\n");
}

function brief(parent, data) {
  const card = element(parent, "article", "kf-brief");
  const targetIsTab = groups.some(group => group.id === data.target);
  const drill = targetIsTab
    ? button(card, "Open brief ↗", () => navigate(data.target), "kf-brief-open")
    : link(card, "Open brief ↗", data.target, "kf-brief-open");
  drill.setAttribute("aria-label", "Open " + data.title + " brief");
  element(card, "h2", "", data.title);
  element(card, "p", "kf-brief-sub", data.subtitle);
  element(card, "strong", "kf-brief-number", data.total);
  element(card, "p", "kf-brief-unit", data.unit);
  const list = element(card, "dl", "kf-brief-facts");
  for (const [label, value] of data.facts) {
    const row = element(list, "div");
    element(row, "dt", "", label);
    element(row, "dd", "", value);
  }
}

function capabilityMatrix(parent, areas, graph) {
  const panel = element(parent, "section", "kf-panel kf-matrix-panel");
  const head = element(panel, "header", "kf-panel-head");
  element(head, "h2", "", "Capability Coverage");
  link(head, "Ontology ↗", "Foundry/Command center/Capability map/Domain capabilities", "kf-panel-action");
  if (!areas.length) {
    element(panel, "p", "kf-empty", "Run Maintain vault to generate verified ontology coverage.");
    return;
  }
  const scroller = element(panel, "div", "kf-matrix-scroll");
  const table = element(scroller, "table", "kf-coverage-table");
  const row = element(element(table, "thead"), "tr");
  for (const column of ["Area", "Families", "Expert briefs", "Workflows", "Practice", "Eval evidence"]) {
    element(row, "th", "", column).scope = "col";
  }
  const body = element(table, "tbody");
  for (const area of areas) {
    const entry = element(body, "tr");
    const title = element(entry, "th");
    title.scope = "row";
    link(title, area.name, area.path);
    link(element(entry, "td"), String(area.families.length), area.path, "kf-matrix-chip");
    const experts = element(entry, "td");
    if (area.experts.length) link(experts, String(area.experts.length), area.path + "#Expert blueprints", "kf-matrix-chip");
    else element(experts, "span", "kf-matrix-empty", "0");
    link(element(entry, "td"), String(area.workflows.length), "Foundry/Command center/Capability map/Vault maintenance", "kf-matrix-chip");
    const paths = [...new Set([...area.experts, ...area.families].flatMap(note =>
      Array.from(note.file.outlinks, ref => ref.path)
    ))];
    for (const [prefix, label] of [["Foundry/Command center/Playbooks/", "Playbook"], ["Foundry/Command center/Runs/", "Attached"]]) {
      const target = paths.find(path => path.startsWith(prefix) && dv.page(path));
      const cell = element(entry, "td");
      if (target) link(cell, label, target, "kf-matrix-chip");
      else element(cell, "span", "kf-matrix-empty", "—").setAttribute("aria-label", "No linked " + (prefix === "Foundry/Command center/Runs/" ? "evaluation evidence" : "playbook"));
    }
  }
  const foot = element(panel, "footer", "kf-panel-foot");
  link(foot, graph?.graph_nodes ? graph.graph_nodes + " nodes / " + graph.graph_links + " links ↗" : "Context index ↗",
       "Foundry/Command center/Context Graph/Index status", "kf-panel-action");
}

function operatingPulse(parent) {
  const panel = element(parent, "section", "kf-panel kf-pulse");
  const head = element(panel, "header", "kf-panel-head");
  element(head, "h2", "", "Operating Pulse");
  button(head, "Review queue ↗", () => navigate("queue"), "kf-jump");
  const main = element(panel, "div", "kf-pulse-main");
  const gauge = element(main, "div", "kf-gauge");
  gauge.style.setProperty("--gauge-share", (agents.length ? runnable / agents.length * 100 : 0) + "%");
  gauge.setAttribute("role", "img");
  gauge.setAttribute("aria-label", runnable + " of " + agents.length + " agents runnable");
  const measure = element(gauge, "div", "kf-gauge-reading");
  element(measure, "strong", "", runnable + "/" + agents.length);
  element(measure, "span", "", "Runnable");
  const measures = element(main, "div", "kf-pulse-measures");
  for (const [label, value, color] of [
    ["Blockers", openQueue.filter(record => status(record) === "blocker").length, "bad"],
    ["Approvals", openQueue.filter(record => status(record) === "approval").length, "warn"],
    ["Inbox", unreadInbox.length, "muted"],
    ["Runs logged", records.runs.length, "good"],
  ]) countRow(measures, label, value, color);
  const queue = element(panel, "div", "kf-pulse-queue");
  compactRows(queue, openQueue.slice(0, 3), record => status(record), "Queue is clear.");
}

function instrument(grid, title, target, reading, action) {
  const panel = element(grid, "section", "kf-panel kf-instrument");
  const heading = element(panel, "header", "kf-panel-head");
  element(heading, "h2", "", title);
  if (reading) element(heading, "span", "kf-caption", reading);
  const body = element(panel, "div", "kf-instrument-body");
  const footer = element(panel, "footer", "kf-panel-foot");
  button(footer, action + " ↗", () => navigate(target), "kf-jump");
  return body;
}

function compactRows(parent, rows, valueFor, empty, detailFor) {
  if (!rows.length) element(parent, "p", "kf-empty", empty);
  for (const record of rows) {
    const row = element(parent, "div", "kf-compact-row");
    const line = element(row, "div", "kf-data-line");
    const title = link(line, record.title, record.path, "kf-record-link");
    title.title = record.title;
    if (record.type === "agents") maturityMarks(line, record.maturity);
    const value = valueFor(record);
    element(line, "span", "kf-indicator kf-" + tone(value), value);
    const detail = detailFor?.(record);
    if (detail) element(row, "div", "kf-caption kf-compact-meta", detail);
  }
}

function maturityMarks(parent, current) {
  const maturity = element(parent, "span", "kf-maturity");
  maturity.setAttribute("role", "img");
  maturity.setAttribute("aria-label", "Maturity " + current + " out of 4");
  for (let level = 1; level <= 4; level++) {
    element(maturity, "i", level <= current ? "kf-filled" : "");
  }
}

function countRow(parent, label, count, color) {
  const row = element(parent, "div", "kf-data-line kf-count-row");
  element(row, "span", "", label);
  element(row, "span", "kf-indicator kf-" + color, count);
}

function section(parent, title, target, size = "") {
  const panel = element(parent, "section", "kf-panel " + size);
  const heading = element(panel, "header", "kf-panel-head");
  element(heading, "h2", "", title);
  if (groups.some(group => group.id === target)) {
    const seeAll = button(heading, "↗", () => navigate(target), "kf-jump");
    seeAll.setAttribute("aria-label", "View all " + groups.find(group => group.id === target).name.toLowerCase());
  } else {
    element(heading, "span", "kf-caption", target);
  }
  return panel;
}

function recordList(parent, rows, { expanded = false, empty = "No records yet." } = {}) {
  if (!rows.length) element(parent, "p", "kf-empty", empty);
  for (const record of rows) {
    const row = element(parent, "article", "kf-row");
    const heading = element(row, "div", "kf-row-head");
    link(heading, record.title, record.path, "kf-record-link");
    if (record.type === "agents") maturityMarks(heading, record.maturity);
    badge(heading, status(record));
    const hasEdit = ["projects", "queue", "inbox", "tasks"].includes(record.type);
    const details = element(row, "div", "kf-row-detail");
    const meta = record.type === "decisions" ? [record.id, record.date].filter(Boolean).join(" · ")
      : record.type === "tasks" ? [record.project, record.stage].filter(Boolean).join(" · ")
      : record.type === "runs" ? [record.agent, record.date].filter(Boolean).join(" · ")
      : expanded && record.type === "queue" ? [record.status, record.date].filter(Boolean).join(" · ") : "";
    if (meta) element(details, "div", "kf-caption", meta);
    if (record.description && (expanded || record.type !== "decisions")) {
      element(details, "div", "kf-description", record.description);
    }
    if (expanded && record.type === "tasks") {
      if (record.checkpoint) element(details, "div", "kf-task-checkpoint", record.checkpoint);
      copyButton(heading, "Copy handoff", taskHandoff(record));
    }
    if (expanded && hasEdit) {
      const edit = button(heading, "Edit", () => showEditor(record), "kf-jump kf-edit");
      edit.setAttribute("aria-label", "Edit " + record.title);
    }
    if (!details.childElementCount) details.remove();
  }
}

function dialog(title) {
  const modal = element(root, "dialog", "kf-dialog");
  const form = element(modal, "form", "kf-form");
  element(form, "h2", "", title);
  modal.setAttribute("aria-label", title);
  const fields = element(form, "div", "kf-fields");
  const error = element(form, "p", "kf-error");
  error.setAttribute("role", "alert");
  const footer = element(form, "div", "kf-form-actions");
  button(footer, "Cancel", () => modal.close());
  const save = element(footer, "button", "kf-button kf-primary", "Save");
  save.type = "submit";
  modal.addEventListener("close", () => modal.remove(), { once: true });
  function open(onSave) {
    form.addEventListener("submit", async event => {
      event.preventDefault();
      error.textContent = "";
      save.disabled = true;
      try {
        const afterClose = await onSave();
        modal.close();
        if (afterClose) await afterClose();
      } catch (failure) {
        error.textContent = failure.message;
      } finally {
        save.disabled = false;
      }
    });
    modal.showModal();
  }
  return { fields, open, save };
}

function field(parent, label, choices, value = "") {
  const wrapper = element(parent, "label", "kf-field");
  element(wrapper, "span", "", label);
  const control = element(wrapper, choices ? "select" : "input", "kf-input");
  if (choices) for (const choice of choices) element(control, "option", "", choice).value = choice;
  control.value = value;
  return control;
}

function projectField(parent, value = "") {
  const names = records.projects.filter(project => !isClosed(project)).map(project => project.title);
  return field(parent, "Project", [...new Set(["", value, ...names])], value);
}

function taskFields(parent, record, withAction = true) {
  const project = projectField(parent, record.project || "");
  const stages = [...new Set([record.stage || taskStages[0], ...taskStages])];
  const stage = field(parent, "Stage", stages, stages[0]);
  const action = withAction ? field(parent, "Next action", null, record.description || "") : null;
  const wrapper = element(parent, "label", "kf-field");
  element(wrapper, "span", "", "Checkpoint");
  const checkpoint = element(wrapper, "textarea", "kf-input");
  checkpoint.rows = 3;
  checkpoint.value = record.checkpoint || "";
  return { project, stage, action, checkpoint, wrappers: [project.parentElement, stage.parentElement, wrapper] };
}

function showEditor(record) {
  const editor = dialog(record.title);
  const isProject = record.type === "projects";
  const isQueue = record.type === "queue";
  const isTask = record.type === "tasks";
  const choices = isTask ? taskStatuses : isProject ? projectStatuses : isQueue ? ["approval review", "blocked", "resolved"] : ["new", "in review", "done"];
  const oldStatus = record.status || choices[0];
  const state = field(editor.fields, "Status", [...new Set([oldStatus, ...choices])], oldStatus);
  const action = isProject || isQueue ? field(editor.fields, "Next action", null, record.description) : null;
  const task = isTask ? taskFields(editor.fields, record) : null;
  editor.open(async () => {
    const file = app.vault.getAbstractFileByPath(record.path);
    if (!file) throw new Error("This record has moved or been removed.");
    await app.fileManager.processFrontMatter(file, properties => {
      properties.status = state.value;
      if (action) {
        properties.next_action = action.value.trim();
        properties.snapshot_date = today();
      }
      if (task) {
        properties.project = task.project.value;
        properties.stage = task.stage.value;
        properties.next_action = task.action.value.trim();
        properties.checkpoint = task.checkpoint.value.trim();
        properties.updated = today();
      }
    });
  });
}

const captureTypes = {
  "Inbox note": { folder: "Foundry/Command center/Inbox", status: "new" },
  Task: { folder: "Foundry/Command center/Foundry/Command center/Actions/Tasks", status: "ready", template: "Task record" },
  Project: { folder: "Foundry/Command center/Projects", status: "planned", template: "Project record" },
  Decision: { folder: "Foundry/Command center/Decisions", status: "proposed", template: "Decision record" },
  Run: { folder: "Foundry/Command center/Runs", status: "queued", template: "Run record" },
};

function showCapture(initial = "Inbox note") {
  const capture = dialog("New record");
  const type = field(capture.fields, "Record type", Object.keys(captureTypes), initial);
  const title = field(capture.fields, "Title");
  title.required = true;
  title.maxLength = 100;
  const summary = field(capture.fields, "Summary");
  const task = taskFields(capture.fields, {}, false);
  const agent = field(capture.fields, "Agent or harness");
  const statusField = field(capture.fields, "Run status", ["queued", "running", "ok", "mixed", "failed", "error"], "queued");
  const updateFields = () => {
    const isTask = type.value === "Task";
    summary.previousElementSibling.textContent = isTask || type.value === "Project" ? "Next action" : "Summary";
    summary.required = isTask;
    for (const wrapper of task.wrappers) wrapper.hidden = !isTask;
    agent.parentElement.hidden = type.value !== "Run";
    statusField.parentElement.hidden = type.value !== "Run";
  };
  type.addEventListener("change", updateFields);
  updateFields();
  capture.save.textContent = "Create note";
  capture.open(async () => {
    const name = title.value.trim().replace(/\.md$/i, "").trim();
    if (!name || /[\\/:*?"<>|#^%\[\]\x00-\x1f]/.test(name) || name.endsWith(".") ||
        /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(name)) {
      throw new Error("Use a note title without file path characters or a trailing period.");
    }

    const settings = captureTypes[type.value];
    const path = settings.folder + "/" + name + ".md";
    const text = summary.value.trim();
    const date = today();
    const quote = value => JSON.stringify(value);
    let properties = "status: " + quote(settings.status);
    if (type.value === "Task") {
      if (!text) throw new Error("Enter a next action for this task.");
      properties += "\nproject: " + quote(task.project.value) + "\nstage: " + quote(task.stage.value)
        + "\nnext_action: " + quote(text) + "\ncheckpoint: " + quote(task.checkpoint.value.trim()) + "\nupdated: " + date;
    }
    if (type.value === "Project") properties += "\nsnapshot_date: " + date + "\nnext_action: " + quote(text);
    if (type.value === "Decision") properties += "\ndecision_title: " + quote(name) + "\nrecorded: " + date + "\nsummary: " + quote(text);
    if (type.value === "Run") properties = "status: " + quote(statusField.value) + "\nagent: " + quote(agent.value.trim()) + "\nrecorded: " + date + "\nsummary: " + quote(text);
    if (type.value === "Inbox note") properties += "\nrecorded: " + date + "\nsummary: " + quote(text);

    let body = "";
    if (settings.template) {
      const template = app.vault.getAbstractFileByPath("Foundry/Command center/Templates/" + settings.template + ".md");
      if (template) body = (await app.vault.cachedRead(template)).replace(/^---\r?\n[\s\S]*?\r?\n---\s*/, "");
    }
    if (!app.vault.getAbstractFileByPath(settings.folder)) {
      await app.vault.createFolder(settings.folder);
    }
    await app.vault.create(path, "---\n" + properties + "\n---\n\n" + body);
    return () => app.workspace.openLinkText(path, source);
  });
}
