(async () => {
  // DESIGN MOCK (research only): reshape the mounted Track Card DOM into the
  // proposed v2 anatomy. Reads the plugin's cached album report; writes nothing.
  const view = app.workspace.activeLeaf.view;
  const root = view.containerEl;
  const plugin = app.plugins.plugins["bob-ledger-tools"];
  const path = view.file.path;
  const card = root.querySelector(".markdown-preview-view .bob-track-card");
  if (!card) return { ok: false, reason: "no card" };
  const report = plugin.albumReportState().report;
  const [stem, , field, file] = path.split("/");
  const value = file.replace(/\.md$/, "");
  const entry = report.albums.find((a) => a.stem === stem);
  const items = entry.tracks.items;
  const item = items.find((i) => i.field === field && i.value === value);
  const total = entry.records;
  const share = total ? item.count / total : 0;
  const ringItems = items.filter((i) => i.field === field);
  const pos = ringItems.findIndex((i) => i.value === value) + 1;
  const plural = entry.plural || "records";
  const noun = entry.noun || "record";
  const fieldDefs = entry.tracks && Array.isArray(report.albums) ? (entry.fields || []) : [];
  const fieldLabel = (fieldDefs.find((f) => f.key === field) || {}).label || field;
  const doc = card.ownerDocument;
  const style = doc.createElement("style");
  style.textContent = `
    .bob-track-card .bob-property-card-tile.mock-disc { width: 44px; height: 44px; border-radius: 50%; border: 3px solid transparent;
      background: radial-gradient(circle, var(--background-primary) 0 33%, transparent 34%) padding-box,
        repeating-radial-gradient(circle, color-mix(in srgb, var(--bob-property-card-accent) 20%, var(--background-primary)) 0 1.1px, color-mix(in srgb, var(--bob-property-card-accent) 7%, var(--background-primary)) 1.1px 2.5px) padding-box,
        conic-gradient(var(--bob-property-card-accent) 0 ${Math.max(share * 100, 0).toFixed(1)}%, color-mix(in srgb, var(--bob-property-card-accent) 18%, var(--background-modifier-border)) ${Math.max(share * 100, 0).toFixed(1)}% 100%) border-box;
      display: grid; place-items: center; box-shadow: none; }
    .bob-track-card .mock-action { margin-inline-start: 0.35em; }
    .bob-track-card .mock-dek b { font-weight: 600; color: var(--text-normal); }
    .bob-track-card .mock-teach code { font-size: 0.86em; }
    .bob-track-card .bob-cabinet-tracks-chip.mock-current { background: var(--bob-property-card-accent); color: var(--background-primary) !important; border-color: var(--bob-property-card-accent); font-weight: 600; }
    .bob-track-card .mock-tracks-row-current .bob-cabinet-tracks-field { color: var(--bob-property-card-accent); font-weight: 600; }
    .bob-track-card .bob-cabinet-tracks-row { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 6px; margin-block: 2px 8px; }
    .bob-track-card .bob-cabinet-tracks-field { min-width: 4.6em; font-size: 0.78em; letter-spacing: 0.06em; text-transform: uppercase; color: var(--text-muted); }
    .bob-track-card .bob-cabinet-tracks-chip { text-decoration: none !important; color: var(--text-normal) !important; padding: 1px 8px; border-radius: 999px; font-size: 0.86em;
      border: 1px solid color-mix(in srgb, var(--bob-property-card-accent) 22%, var(--background-modifier-border)); background: var(--background-primary); }
    .bob-track-card .bob-cabinet-tracks-chip.is-empty { border-style: dashed; opacity: 0.5; }
    .bob-track-card .bob-cabinet-tracks-count { font-size: 0.75em; color: var(--text-faint); margin-inline: -2px 4px; font-variant-numeric: tabular-nums; }
    .bob-track-card-surface .el-h2 { border-block-start: 0 !important; padding-block-start: 0 !important; }
  `;
  doc.head.appendChild(style);
  // Tile: disc with a share-of-album arc.
  const tile = card.querySelector(".bob-property-card-tile");
  tile.classList.add("mock-disc");
  tile.setAttribute("title", `${item.count} of ${total} ${plural} (${Math.round(share * 100)}%)`);
  // Actions: ＋ noun (copies a capture draft seeded with this value) and ⊞ Schema.
  const actions = card.querySelector(".bob-property-card-actions");
  const openRecord = actions.querySelector(".bob-track-card-open-record");
  openRecord.textContent = `＋ ${noun}`;
  const schema = openRecord.cloneNode(true);
  schema.textContent = "⊞ Schema";
  schema.classList.add("mock-action");
  actions.appendChild(schema);
  // Dek from the report: count, cross-field facet, newest.
  const sub = card.querySelector(".bob-property-card-subtitle");
  if (item.count > 0) {
    sub.innerHTML = `<span class="mock-dek"><b>${item.count}</b> of ${total} ${plural} · 🌱 ${item.count} Seed · newest Dec 3</span>`;
  } else {
    sub.innerHTML = `<span class="mock-teach">No ${plural} yet — set <code>${field}: ${value}</code> on a ${noun}, or press <b>＋ ${noun}</b>.</span>`;
  }
  // Drop the empty duplicate cabinets container.
  const stacks = card.querySelectorAll(".bob-property-card-cabinets");
  if (stacks.length > 1 && !stacks[0].children.length) stacks[0].remove();
  // Tracks cabinet (tracklist) above Properties, shown open for illustration.
  const records = card.querySelector('[data-cabinet-kind="records"]');
  const tracks = records.cloneNode(true);
  tracks.setAttribute("data-cabinet-kind", "tracks");
  tracks.querySelector(".bob-cabinet-noun").textContent = "Tracks";
  const fieldCount = new Set(items.map((i) => i.field)).size;
  tracks.querySelector(".bob-cabinet-summary").textContent = `${items.length} tracks · ${fieldCount} fields`;
  tracks.querySelector(".bob-cabinet-chevron").textContent = "▾";
  records.querySelector("kbd").textContent = "-2";
  tracks.querySelector("kbd").textContent = "-1";
  const drawer = tracks.querySelector(".bob-cabinet-drawer");
  drawer.setAttribute("data-open", "true");
  const inner = drawer.querySelector(".bob-cabinet-drawer-inner");
  inner.removeAttribute("inert");
  const fields = [...new Set(items.map((i) => i.field))];
  const ul = doc.createElement("ul");
  ul.className = "bob-cabinet-tracks-list";
  for (const f of fields) {
    const li = doc.createElement("li");
    li.className = "bob-cabinet-tracks-row" + (f === field ? " mock-tracks-row-current" : "");
    const label = doc.createElement("span");
    label.className = "bob-cabinet-tracks-field";
    label.textContent = ((entry.fields || []).find((x) => x.key === f) || {}).label || f;
    li.appendChild(label);
    for (const t of items.filter((i) => i.field === f)) {
      const a = doc.createElement("a");
      a.className = "internal-link bob-cabinet-tracks-chip" + (t.count ? "" : " is-empty") + (t.path === path ? " mock-current" : "");
      a.textContent = t.label;
      li.appendChild(a);
      const c = doc.createElement("span");
      c.className = "bob-cabinet-tracks-count";
      c.textContent = ` ${t.count}`;
      li.appendChild(c);
    }
    ul.appendChild(li);
  }
  const content = inner.querySelector(".bob-cabinet-provider-content") || inner;
  content.innerHTML = "";
  content.appendChild(ul);
  records.parentNode.insertBefore(tracks, records.nextSibling);
  try { drawer.style.gridTemplateRows = "1fr"; drawer.style.display = "grid"; inner.style.overflow = "visible"; } catch (_) {}
  // Foot stamp.
  const stamp = card.querySelector(".bob-property-card-foot-stamp");
  if (stamp) stamp.textContent = "generated · current";
  // Rail: album + position in the step row; one field arm when prev == next.
  const parent = card.querySelector('[data-rail="parent"]');
  if (parent) {
    parent.querySelector(".bob-property-card-rail-glyph").textContent = "";
    parent.querySelector(".bob-property-card-rail-label-wide").textContent = `${entry.emoji || ""} ${entry.title} · ${pos} of ${ringItems.length}`;
  }
  const prevArm = card.querySelector('.bob-property-card-group-arm[data-group="prev"]');
  const nextArm = card.querySelector('.bob-property-card-group-arm[data-group="next"]');
  if (prevArm && nextArm && prevArm.getAttribute("href") === nextArm.getAttribute("href")) {
    prevArm.style.visibility = "hidden";
    const lbl = nextArm.querySelector(".bob-property-card-group-label");
    lbl.textContent = `⇄ ${lbl.textContent}`;
    const wrap = nextArm.querySelector(".bob-property-card-group-wrap");
    if (wrap) wrap.remove();
    const glyph = nextArm.querySelector(".bob-property-card-group-glyph");
    if (glyph) glyph.remove();
  }
  // Absorb the stored header (walk line + [!track] callout) at render time.
  const surface = root.querySelector(".markdown-preview-view");
  let hidden = 0;
  for (const el of Array.from(surface.querySelectorAll(".markdown-preview-section > div"))) {
    const t = (el.textContent || "").trim();
    if (el.querySelector('.callout[data-callout="track"]') || /^‹/.test(t)) { el.style.display = "none"; hidden += 1; }
  }
  try { view.previewMode.applyScroll(0); } catch (_) {}
  return { ok: true, share, pos, hidden };
})()
