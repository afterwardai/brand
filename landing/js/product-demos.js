/**
 * Afterward AI — Langfuse-Inspired LLM Observability, Agent Graph,
 * Smart Cleanup Studio & Afterward Factory Workbench
 */
(function (global) {
  'use strict';

  const studioState = {
    activeTab: 'traces', // 'traces' | 'graph' | 'cleanup'
    selectedSpanId: 'gen-1',
    selectedGraphId: 'node-llm',
    reclaimed: false
  };

  const traceNodes = [
    {
      id: 'trace-root',
      depth: 0,
      kind: 'SPAN',
      kindClass: 'kind-span',
      barClass: 'bar-span',
      name: 'agent.release-audit',
      duration: '168s',
      leftPct: 0,
      widthPct: 100,
      modelOrTool: 'Afterward Factory + Claude Sonnet 4.5',
      tokens: '68.4K total',
      cost: '$2.38',
      cache: '74% cached',
      input: 'spec: "Audit v4.22.0..v4.22.1 breaking changes, verify :web healthcheck, draft release notes."',
      output: 'status: completed · 21 tool calls (0 failed) · 1 deployment guide + 1 verified hotfix PR.'
    },
    {
      id: 'span-scan',
      depth: 1,
      kind: 'SPAN',
      kindClass: 'kind-span',
      barClass: 'bar-span',
      name: 'context.git-worktree-scan',
      duration: '1.8s',
      leftPct: 1,
      widthPct: 4,
      modelOrTool: 'git worktree + ripgrep',
      tokens: '0 tok',
      cost: '$0.00',
      cache: 'Local index',
      input: 'git rev-list --left-right v4.22.0...v4.22.1 && git status --porcelain',
      output: 'Indexed 142 changed files across 3 routes; excluded 44.2 GB in target/ and node_modules/.'
    },
    {
      id: 'gen-1',
      depth: 1,
      kind: 'GEN',
      kindClass: 'kind-gen',
      barClass: 'bar-gen',
      name: 'claude-sonnet-4-5 · breaking-diff',
      duration: '35s',
      leftPct: 5,
      widthPct: 24,
      modelOrTool: 'claude-sonnet-4-5',
      tokens: '24.1K in → 1.8K out',
      cost: '$0.61',
      cache: '78% prompt cache',
      input: 'User: "Since 4.22.0, are there any breaking changes? Give me a deployment guide."\nSystem: Local git context attached (18 snippets).',
      output: 'Identified 2 migration steps: OAuth token TTL header rename and Redis pool timeout default (5s → 8s).'
    },
    {
      id: 'tool-diff',
      depth: 2,
      kind: 'TOOL',
      kindClass: 'kind-tool',
      barClass: 'bar-tool',
      name: 'git.diff v4.22.0..v4.22.1',
      duration: '1.2s',
      leftPct: 11,
      widthPct: 6,
      modelOrTool: 'git.diff',
      tokens: '1.4K ctx',
      cost: '$0.00',
      cache: 'Exit 0',
      input: '{ "base": "v4.22.0", "head": "v4.22.1", "paths": ["src/auth", "config/"] }',
      output: '+48 -19 lines across auth/session.ts and config/pool.toml'
    },
    {
      id: 'tool-grep',
      depth: 2,
      kind: 'TOOL',
      kindClass: 'kind-tool',
      barClass: 'bar-tool',
      name: 'grep ":web" healthcheck',
      duration: '0.9s',
      leftPct: 18,
      widthPct: 5,
      modelOrTool: 'ripgrep',
      tokens: '620 ctx',
      cost: '$0.00',
      cache: 'Exit 0',
      input: '{ "pattern": ":web", "glob": "apps/**/routes.*" }',
      output: 'Matched 4 route handlers; /healthz returns 200 OK with pool latency check.'
    },
    {
      id: 'idle-gap',
      depth: 1,
      kind: 'IDLE',
      kindClass: 'kind-idle',
      barClass: 'bar-idle',
      name: 'away.gap (42m 10s excluded)',
      duration: 'excluded',
      leftPct: 30,
      widthPct: 16,
      isIdle: true,
      modelOrTool: 'Human away from keyboard',
      tokens: '0 tok',
      cost: '$0.00',
      cache: 'Stripped',
      input: 'Session paused at 14:12:04 while awaiting human review; resumed at 14:54:14.',
      output: 'Excluded from working-time waterfall so latency and throughput remain honest.'
    },
    {
      id: 'gen-2',
      depth: 1,
      kind: 'GEN',
      kindClass: 'kind-gen',
      barClass: 'bar-gen',
      name: 'claude-sonnet-4-5 · release-notes',
      duration: '22s',
      leftPct: 47,
      widthPct: 18,
      modelOrTool: 'claude-sonnet-4-5',
      tokens: '18.2K in → 1.1K out',
      cost: '$0.38',
      cache: '82% prompt cache',
      input: 'User: "Summarize core highlights for release notes and validate :web healthcheck."',
      output: 'Drafted concise release changelog with exact commit SHAs and rollout checklist.'
    },
    {
      id: 'tool-test',
      depth: 1,
      kind: 'TOOL',
      kindClass: 'kind-tool',
      barClass: 'bar-tool',
      name: 'cargo.test --workspace',
      duration: '48s',
      leftPct: 66,
      widthPct: 33,
      modelOrTool: 'cargo test',
      tokens: '3.2K log',
      cost: '$0.00',
      cache: '18/18 passed',
      input: 'cargo test --workspace --release (inside isolated worktree wt/hotfix-4221)',
      output: '18 passed, 0 failed · Build artifacts flagged as Rebuildable (4.8 GB) for Afterward.'
    }
  ];

  const graphNodes = [
    {
      id: 'node-spec',
      step: '01 · Input',
      title: 'Spec & Prompt',
      sub: 'User specification parsed with file references',
      stat: '1 spec · 4 files',
      detail: 'Prompts naming exact files averaged 8 turns to completion vs 5 ungrounded turns. Tracked automatically in Afterward.'
    },
    {
      id: 'node-forkhand',
      step: '02 · Isolate',
      title: 'Afterward Factory worktrees',
      sub: '3 parallel git worktree cells spawned',
      stat: '0 collisions',
      detail: 'Each agent executes inside its own isolated worktree without modifying your primary checked-out branch.'
    },
    {
      id: 'node-llm',
      step: '03 · Observe',
      title: 'LLM + Tool Spans',
      sub: 'Generations, tool calls & cache hits captured',
      stat: '68.4K tok · $2.38',
      detail: 'Every prompt, completion, token count, and tool output is indexed locally into SQLite with away-time gaps stripped.'
    },
    {
      id: 'node-gate',
      step: '04 · Verify',
      title: 'Test & PR Gate',
      sub: 'Automated test suite gates PR creation',
      stat: '18/18 passed',
      detail: 'Only worktrees passing verification open ready-to-review pull requests with concise diff summaries.'
    },
    {
      id: 'node-glean',
      step: '05 · Reclaim',
      title: 'Afterward cleanup',
      sub: 'Regret-sorted targets & snapshot guard',
      stat: '129.95 GB safe',
      detail: 'Rebuildable build targets and merged worktrees clear safely while uncommitted worktrees trigger a local snapshot first.'
    }
  ];

  const cleanupCategories = [
    {
      id: 'rebuildable',
      dotColor: 'var(--accent-emerald)',
      title: 'Rebuildable · 6 projects & 13 tool caches',
      subtitle: 'target/debug (44.2 GB), node_modules (21.8 GB), .next & Claude caches',
      regret: 'Rebuilds in a few minutes',
      sizeGB: 80.33,
      sizeText: '80.33 GB',
      checked: true
    },
    {
      id: 'remote',
      dotColor: 'var(--accent-indigo-text)',
      title: 'On a remote · 10 workspaces, PR merged or closed',
      subtitle: 'wt/richmond, dsh-614c2afd-2927 and 8 more Afterward Factory worktrees',
      regret: 'Recreate from GitHub in 1 min',
      sizeGB: 49.62,
      sizeText: '49.62 GB',
      checked: true
    },
    {
      id: 'only-here',
      dotColor: 'var(--accent-amber)',
      title: 'Only here · 29 workspaces with uncommitted changes',
      subtitle: 'wt/arc3482, architecture-investigation-dcccd6',
      regret: 'Auto-snapshot saved before removal',
      sizeGB: 10.82,
      sizeText: '10.82 GB',
      checked: false
    }
  ];

  const forkhandState = {
    selectedId: 'wt-auth',
    running: false,
    cells: [
      {
        id: 'wt-auth',
        branch: 'wt/auth-refresh',
        task: 'Rotate OAuth refresh tokens with sliding window',
        status: 'PR #418 ready',
        ready: true,
        progress: 100,
        detail: '18/18 passed · 4 files (+142 / -29)'
      },
      {
        id: 'wt-span',
        branch: 'wt/span-rollup',
        task: 'Exclude away-time gaps from session waterfall',
        status: 'PR #419 ready',
        ready: true,
        progress: 100,
        detail: '12/12 passed · 3 files (+96 / -18)'
      },
      {
        id: 'wt-cache',
        branch: 'wt/cache-index',
        task: 'Rank orphaned Cargo targets by rebuild cost',
        status: 'Testing · 9/11',
        ready: false,
        progress: 78,
        detail: '9/11 passed · running integration suite'
      }
    ]
  };

  function formatGB(num) {
    return num.toFixed(2) + ' GB';
  }

  function renderTracesView() {
    const selected =
      traceNodes.find(function (n) {
        return n.id === studioState.selectedSpanId;
      }) || traceNodes[0];

    return (
      '<div class="studio-summary-bar">' +
      '  <div class="studio-kpi-group tabular-nums">' +
      '    <span>Trace: <strong>agent.release-audit</strong></span>' +
      '    <span>Working time: <strong>2m 48s</strong></span>' +
      '    <span>Away excluded: <strong style="color: var(--accent-cyan);">42m 10s</strong></span>' +
      '    <span>Cost: <strong>$2.38</strong></span>' +
      '    <span>Cache hit: <strong style="color: var(--accent-emerald-text);">74%</strong></span>' +
      '  </div>' +
      '  <span class="font-mono" style="font-size: 0.75rem; color: var(--text-dim);">Click any span to inspect prompt, tools &amp; tokens</span>' +
      '</div>' +
      '<div class="trace-workspace">' +
      '  <div class="trace-timeline-pane">' +
      '    <div class="trace-ruler tabular-nums">' +
      '      <span>Hierarchy &amp; Observation</span>' +
      '      <span>Working Timeline 0s to 168s</span>' +
      '    </div>' +
      '    <div class="trace-rows" role="listbox" aria-label="LLM trace waterfall">' +
      traceNodes
        .map(function (node) {
          const isSel = node.id === selected.id;
          const indentPx = node.depth * 14;
          return (
            '<button type="button" class="trace-node-btn ' +
            (node.isIdle ? 'trace-node-btn--idle' : '') +
            '" role="option" aria-selected="' +
            (isSel ? 'true' : 'false') +
            '" data-trace-id="' +
            node.id +
            '">' +
            '  <div class="trace-tree-cell" style="padding-left: ' +
            indentPx +
            'px;">' +
            '    <span class="trace-kind ' +
            node.kindClass +
            '">' +
            node.kind +
            '</span>' +
            '    <span class="trace-node-label">' +
            node.name +
            '</span>' +
            '  </div>' +
            '  <div class="waterfall-cell">' +
            '    <div class="waterfall-track">' +
            '      <div class="waterfall-bar ' +
            node.barClass +
            '" style="left: ' +
            node.leftPct +
            '%; width: ' +
            node.widthPct +
            '%;"></div>' +
            '    </div>' +
            '    <span class="waterfall-dur tabular-nums">' +
            node.duration +
            '</span>' +
            '  </div>' +
            '</button>'
          );
        })
        .join('') +
      '    </div>' +
      '  </div>' +
      '  <aside class="trace-inspector-pane" aria-label="Span detail inspector">' +
      '    <div class="inspector-head">' +
      '      <div style="display: flex; align-items: center; gap: 0.5rem; min-width: 0;">' +
      '        <span class="trace-kind ' +
      selected.kindClass +
      '">' +
      selected.kind +
      '</span>' +
      '        <strong class="truncate" style="font-size: 0.875rem;">' +
      selected.name +
      '</strong>' +
      '      </div>' +
      '      <span class="font-mono" style="font-size: 0.75rem; color: var(--accent-cyan);">' +
      selected.modelOrTool +
      '</span>' +
      '    </div>' +
      '    <div class="inspector-meta-grid tabular-nums">' +
      '      <div class="inspector-stat"><div class="inspector-stat-label">Duration</div><div class="inspector-stat-val">' +
      selected.duration +
      '</div></div>' +
      '      <div class="inspector-stat"><div class="inspector-stat-label">Tokens</div><div class="inspector-stat-val">' +
      selected.tokens +
      '</div></div>' +
      '      <div class="inspector-stat"><div class="inspector-stat-label">Cost</div><div class="inspector-stat-val">' +
      selected.cost +
      '</div></div>' +
      '      <div class="inspector-stat"><div class="inspector-stat-label">Cache / Status</div><div class="inspector-stat-val">' +
      selected.cache +
      '</div></div>' +
      '    </div>' +
      '    <div class="inspector-code-block">' +
      '      <span class="inspector-code-label">INPUT / CONTEXT</span>' +
      '      <div style="white-space: pre-wrap;">' +
      selected.input +
      '</div>' +
      '    </div>' +
      '    <div class="inspector-code-block">' +
      '      <span class="inspector-code-label">OUTPUT / ARTIFACT</span>' +
      '      <div style="white-space: pre-wrap;">' +
      selected.output +
      '</div>' +
      '    </div>' +
      '  </aside>' +
      '</div>'
    );
  }

  function renderGraphView() {
    const selected =
      graphNodes.find(function (n) {
        return n.id === studioState.selectedGraphId;
      }) || graphNodes[2];

    return (
      '<div class="studio-summary-bar">' +
      '  <div class="studio-kpi-group">' +
      '    <span>Execution path: <strong>Spec → Afterward Factory → LLM spans → Test gate → Afterward</strong></span>' +
      '  </div>' +
      '  <span class="font-mono" style="font-size: 0.75rem; color: var(--text-dim);">Click any stage to inspect observability telemetry</span>' +
      '</div>' +
      '<div class="graph-workspace">' +
      '  <div class="graph-flow-grid" role="listbox" aria-label="Agent execution graph">' +
      graphNodes
        .map(function (node) {
          const isSel = node.id === selected.id;
          return (
            '<button type="button" class="graph-node-card" role="option" aria-selected="' +
            (isSel ? 'true' : 'false') +
            '" data-graph-id="' +
            node.id +
            '">' +
            '  <div>' +
            '    <div class="font-mono" style="font-size: 0.75rem; color: var(--text-dim);">' +
            node.step +
            '</div>' +
            '    <div class="graph-node-title" style="margin-top: 0.35rem;">' +
            node.title +
            '</div>' +
            '    <div class="graph-node-sub" style="margin-top: 0.25rem;">' +
            node.sub +
            '</div>' +
            '  </div>' +
            '  <div class="graph-node-stat tabular-nums">' +
            node.stat +
            '</div>' +
            '</button>'
          );
        })
        .join('') +
      '  </div>' +
      '  <div class="graph-detail-strip">' +
      '    <div><strong style="color: var(--text-main);">' +
      selected.title +
      ':</strong> ' +
      selected.detail +
      '</div>' +
      '    <button type="button" class="btn btn-rounded btn-sm btn-ghost" data-studio-switch="traces">Open Waterfall →</button>' +
      '  </div>' +
      '</div>'
    );
  }

  function renderCleanupView() {
    let selectedGB = 0;
    let onlyHereUnselected = 0;
    let onlyHereSelected = false;

    cleanupCategories.forEach(function (cat) {
      if (cat.checked) {
        selectedGB += cat.sizeGB;
        if (cat.id === 'only-here') onlyHereSelected = true;
      } else if (cat.id === 'only-here') {
        onlyHereUnselected += cat.sizeGB;
      }
    });

    const msg =
      onlyHereUnselected > 0
        ? 'Another <strong style="color: var(--text-main);">' +
          formatGB(onlyHereUnselected) +
          '</strong> has uncommitted edits and waits for your review.'
        : 'Local APFS/git snapshot armed before any uncommitted worktree is cleared.';

    return (
      '<div class="studio-summary-bar">' +
      '  <div class="studio-kpi-group tabular-nums">' +
      '    <span>Volume: <strong>Macintosh HD</strong></span>' +
      '    <span>Free before: <strong>372.85 GB</strong></span>' +
      '    <span>Snapshot guard: <strong style="color: var(--accent-emerald-text);">Enabled</strong></span>' +
      '  </div>' +
      '  <span class="font-mono" style="font-size: 0.75rem; color: var(--text-dim);">Sorted by cost of losing it</span>' +
      '</div>' +
      '<div class="cleanup-workspace">' +
      '  <div class="cleanup-top-row">' +
      '    <div>' +
      '      <span class="cleanup-total tabular-nums">' +
      formatGB(selectedGB) +
      '</span>' +
      '      <span style="margin-left: 0.65rem; font-size: 0.9375rem; color: var(--text-muted);">can go without losing work. ' +
      msg +
      '</span>' +
      '    </div>' +
      '  </div>' +
      '  <div>' +
      '    <div class="cleanup-bar" aria-hidden="true">' +
      '      <div style="width: 57%; background-color: var(--accent-emerald); border-radius: 0;"></div>' +
      '      <div style="width: 35%; background-color: var(--accent-indigo);"></div>' +
      '      <div style="width: 8%; background-color: var(--accent-amber); border-radius: 0 9999px 9999px 0;"></div>' +
      '    </div>' +
      '    <div class="cleanup-legend tabular-nums">' +
      '      <span style="display: inline-flex; align-items: center; gap: 0.4rem;"><span style="width: 8px; height: 8px; border-radius: 0; background-color: var(--accent-emerald);"></span>Rebuildable 80.33 GB</span>' +
      '      <span style="display: inline-flex; align-items: center; gap: 0.4rem;"><span style="width: 8px; height: 8px; border-radius: 0; background-color: var(--accent-indigo);"></span>On a remote 49.62 GB</span>' +
      '      <span style="display: inline-flex; align-items: center; gap: 0.4rem;"><span style="width: 8px; height: 8px; border-radius: 0; background-color: var(--accent-amber);"></span>Only here 10.82 GB</span>' +
      '    </div>' +
      '  </div>' +
      '  <div class="cleanup-table">' +
      cleanupCategories
        .map(function (cat) {
          return (
            '<label class="cleanup-row">' +
            '  <div style="display: flex; align-items: flex-start; gap: 0.75rem; min-width: 0;">' +
            '    <input type="checkbox" class="glean-check" data-cleanup-cat="' +
            cat.id +
            '" ' +
            (cat.checked ? 'checked' : '') +
            ' />' +
            '    <div class="min-w-0">' +
            '      <div style="display: flex; align-items: center; gap: 0.45rem;">' +
            '        <span style="width: 7px; height: 7px; border-radius: 0; background-color: ' +
            cat.dotColor +
            '; flex-shrink: 0;"></span>' +
            '        <span class="truncate" style="font-size: 0.8125rem; font-weight: 500; color: var(--text-main);">' +
            cat.title +
            '</span>' +
            '      </div>' +
            '      <div class="truncate font-mono" style="margin-top: 0.2rem; font-size: 0.75rem; color: var(--text-dim);">' +
            cat.subtitle +
            '</div>' +
            '    </div>' +
            '  </div>' +
            '  <div class="cleanup-regret">' +
            cat.regret +
            '</div>' +
            '  <div class="font-mono tabular-nums" style="text-align: right; font-size: 0.8125rem; font-weight: 600; color: var(--text-main); white-space: nowrap;">' +
            cat.sizeText +
            '</div>' +
            '</label>'
          );
        })
        .join('') +
      '  </div>' +
      '  <div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.875rem;">' +
      '    <span style="font-size: 0.8125rem; color: var(--text-muted);">Nothing is removed until you confirm. ' +
      (onlyHereSelected
        ? 'A local snapshot will be saved first.'
        : 'Safe categories pre-selected.') +
      '</span>' +
      '    <button type="button" class="btn btn-rounded btn-md btn-primary tabular-nums" data-cleanup-reclaim="true">' +
      (studioState.reclaimed
        ? 'Reclaimed ' + formatGB(selectedGB) + ' ✓'
        : 'Reclaim ' + formatGB(selectedGB)) +
      '</button>' +
      '  </div>' +
      '</div>'
    );
  }

  function renderStudio() {
    const body = document.getElementById('studio-body');
    if (!body) return;

    document.querySelectorAll('[data-studio-tab]').forEach(function (tab) {
      const active = tab.getAttribute('data-studio-tab') === studioState.activeTab;
      tab.setAttribute('aria-selected', active ? 'true' : 'false');
    });

    if (studioState.activeTab === 'traces') {
      body.innerHTML = renderTracesView();
    } else if (studioState.activeTab === 'graph') {
      body.innerHTML = renderGraphView();
    } else {
      body.innerHTML = renderCleanupView();
    }
  }

  function renderForkhandWorkbench() {
    const container = document.getElementById('forkhand-workbench');
    if (!container) return;

    const selected =
      forkhandState.cells.find(function (c) {
        return c.id === forkhandState.selectedId;
      }) || forkhandState.cells[0];

    container.innerHTML =
      '<div style="display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; margin-bottom: 0.25rem;">' +
      '  <span class="font-mono" style="font-size: 0.75rem; color: var(--text-muted);">3 isolated git worktree cells</span>' +
      '  <button type="button" class="btn btn-rounded btn-sm btn-ghost" data-forkhand-run="true">' +
      (forkhandState.running ? 'Running cells…' : 'Simulate run') +
      '</button>' +
      '</div>' +
      forkhandState.cells
        .map(function (cell) {
          const isSel = cell.id === selected.id;
          return (
            '<button type="button" class="worktree-row" aria-selected="' +
            (isSel ? 'true' : 'false') +
            '" data-worktree-id="' +
            cell.id +
            '">' +
            '  <div style="display: flex; align-items: center; justify-content: space-between; gap: 0.5rem;">' +
            '    <span class="font-mono" style="font-size: 0.75rem; font-weight: 500;">' +
            cell.branch +
            '</span>' +
            '    <span class="digest-chip ' +
            (cell.ready ? 'chip-emerald' : 'chip-cyan') +
            '">' +
            cell.status +
            '</span>' +
            '  </div>' +
            '  <div style="font-size: 0.75rem; color: var(--text-muted);">' +
            cell.task +
            '</div>' +
            '  <div class="worktree-progress-track">' +
            '    <div class="worktree-progress-fill" style="width: ' +
            cell.progress +
            '%; background-color: ' +
            (cell.ready ? 'var(--accent-emerald)' : 'var(--accent-cyan)') +
            ';"></div>' +
            '  </div>' +
            '</button>'
          );
        })
        .join('') +
      '<div class="font-mono" style="font-size: 0.75rem; color: var(--text-muted); padding-top: 0.25rem;">' +
      '<strong style="color: var(--text-main);">' +
      selected.branch +
      ':</strong> ' +
      selected.detail +
      '</div>';
  }

  function simulateForkhand() {
    if (forkhandState.running) return;
    forkhandState.running = true;
    forkhandState.cells.forEach(function (c, i) {
      c.ready = false;
      c.progress = 30 + i * 12;
      c.status = 'Branching…';
    });
    renderForkhandWorkbench();

    setTimeout(function () {
      forkhandState.cells[0].ready = true;
      forkhandState.cells[0].progress = 100;
      forkhandState.cells[0].status = 'PR #418 ready';
      forkhandState.cells[1].progress = 76;
      forkhandState.cells[1].status = 'Testing…';
      forkhandState.cells[2].progress = 58;
      forkhandState.cells[2].status = 'Coding…';
      renderForkhandWorkbench();
    }, 600);

    setTimeout(function () {
      forkhandState.cells[1].ready = true;
      forkhandState.cells[1].progress = 100;
      forkhandState.cells[1].status = 'PR #419 ready';
      forkhandState.cells[2].ready = true;
      forkhandState.cells[2].progress = 100;
      forkhandState.cells[2].status = 'PR #420 ready';
      forkhandState.cells[2].detail = '11/11 passed · 2 files (+64 / -11)';
      forkhandState.running = false;
      renderForkhandWorkbench();
      if (global.AfterwardUI) {
        global.AfterwardUI.showToast('3 isolated worktrees finished · 3 PRs ready');
      }
    }, 1350);
  }

  function bindEvents() {
    document.querySelectorAll('[data-studio-tab]').forEach(function (tab) {
      tab.addEventListener('click', function () {
        studioState.activeTab = tab.getAttribute('data-studio-tab');
        renderStudio();
      });
    });

    const studioBody = document.getElementById('studio-body');
    if (studioBody) {
      studioBody.addEventListener('click', function (e) {
        const traceBtn = e.target.closest('[data-trace-id]');
        if (traceBtn) {
          studioState.selectedSpanId = traceBtn.getAttribute('data-trace-id');
          renderStudio();
          return;
        }

        const graphBtn = e.target.closest('[data-graph-id]');
        if (graphBtn) {
          studioState.selectedGraphId = graphBtn.getAttribute('data-graph-id');
          renderStudio();
          return;
        }

        const switchBtn = e.target.closest('[data-studio-switch]');
        if (switchBtn) {
          studioState.activeTab = switchBtn.getAttribute('data-studio-switch');
          renderStudio();
          return;
        }

        const reclaimBtn = e.target.closest('[data-cleanup-reclaim]');
        if (reclaimBtn) {
          const selected = cleanupCategories.filter(function (c) {
            return c.checked;
          });
          const total = selected.reduce(function (sum, c) {
            return sum + c.sizeGB;
          }, 0);
          if (total <= 0) {
            if (global.AfterwardUI) {
              global.AfterwardUI.showToast('Select at least one category to reclaim');
            }
            return;
          }
          studioState.reclaimed = true;
          renderStudio();
          const hasOnlyHere = selected.some(function (c) {
            return c.id === 'only-here';
          });
          if (global.AfterwardUI) {
            global.AfterwardUI.showToast(
              hasOnlyHere
                ? 'Saved local snapshot first · Reclaimed ' + formatGB(total)
                : 'Reclaimed ' + formatGB(total) + ' without losing work'
            );
          }
        }
      });

      studioBody.addEventListener('change', function (e) {
        const checkbox = e.target.closest('[data-cleanup-cat]');
        if (!checkbox) return;
        const id = checkbox.getAttribute('data-cleanup-cat');
        const cat = cleanupCategories.find(function (c) {
          return c.id === id;
        });
        if (!cat) return;
        cat.checked = checkbox.checked;
        studioState.reclaimed = false;
        renderStudio();
      });
    }

    const forkhandWorkbench = document.getElementById('forkhand-workbench');
    if (forkhandWorkbench) {
      forkhandWorkbench.addEventListener('click', function (e) {
        const runBtn = e.target.closest('[data-forkhand-run]');
        if (runBtn) {
          simulateForkhand();
          return;
        }
        const row = e.target.closest('[data-worktree-id]');
        if (row) {
          forkhandState.selectedId = row.getAttribute('data-worktree-id');
          renderForkhandWorkbench();
        }
      });
    }
  }

  function init() {
    renderStudio();
    renderForkhandWorkbench();
    bindEvents();
  }

  global.AfterwardDemos = {
    init: init
  };
})(window);
