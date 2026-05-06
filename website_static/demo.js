/* AI-LEO Policy Simulator -- static demo preview (Phase C9.4)
 * Vanilla JS only. No external dependencies, no CDNs, no backend calls.
 * Loads curated JSON from assets/demo_data/ and renders into named mounts.
 */
(function () {
  "use strict";

  var DATA_DIR = "assets/demo_data/";
  var FILES = {
    scenarioSummary: DATA_DIR + "scenario_summary_1000sat.json",
    orbitSample: DATA_DIR + "orbit_sample_1000sat.json",
    conjunctionEvents: DATA_DIR + "conjunction_events_sample_1000sat.json",
    policySummary: DATA_DIR + "policy_summary_1000sat.json",
    operatorBurden: DATA_DIR + "operator_burden_1000sat.json",
    aiTriage: DATA_DIR + "ai_triage_sample_1000sat.json"
  };

  var OPERATOR_COLORS = {
    OP_A: "#22d3ee",
    OP_B: "#fbbf24",
    OP_C: "#a78bfa",
    OP_D: "#f87171",
    OP_E: "#34d399",
    OP_F: "#60a5fa"
  };
  var DEFAULT_COLOR = "#94a3b8";
  var EARTH_RADIUS_KM = 6371;

  function $(id) {
    return document.getElementById(id);
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function setStatus(mount, kind, message) {
    if (!mount) {
      return;
    }
    mount.innerHTML = "";
    var p = el("p", "demo-status demo-status-" + kind, message);
    mount.appendChild(p);
  }

  function fmtNumber(value, digits) {
    if (value === null || value === undefined || Number.isNaN(value)) {
      return "n/a";
    }
    if (typeof value !== "number") {
      return String(value);
    }
    if (Number.isInteger(value) && Math.abs(value) < 1e6) {
      return value.toLocaleString();
    }
    return value.toFixed(digits === undefined ? 3 : digits);
  }

  function fmtPct(value, digits) {
    if (value === null || value === undefined || Number.isNaN(value)) {
      return "n/a";
    }
    return (value * 100).toFixed(digits === undefined ? 1 : digits) + "%";
  }

  function loadJson(url) {
    return fetch(url, { cache: "no-store" }).then(function (response) {
      if (!response.ok) {
        throw new Error("HTTP " + response.status + " for " + url);
      }
      return response.json();
    });
  }

  function operatorColor(op) {
    if (op && OPERATOR_COLORS[op]) {
      return OPERATOR_COLORS[op];
    }
    return DEFAULT_COLOR;
  }

  // --- scenario summary ---------------------------------------------------
  function renderScenarioSummary(data) {
    var mount = $("scenario-summary-mount");
    if (!mount) {
      return;
    }
    mount.innerHTML = "";

    var n_sat = data.n_satellites;
    var n_events = data.n_candidate_events;
    var n_decisions = data.n_policy_decisions;
    var pos_rate = data.target_positive_rate;
    var regimes = (data.regimes || []).join(", ");
    var best_strict = data.best_strict_model || {};
    var best_overall = data.best_overall_model || {};

    var cards = [
      { label: "Synthetic satellites", value: fmtNumber(n_sat) },
      { label: "Conjunction-screening candidates", value: fmtNumber(n_events) },
      { label: "Policy decision rows (R0/R1/R2)", value: fmtNumber(n_decisions) },
      { label: "Unresolved-action positive rate", value: fmtPct(pos_rate) },
      { label: "Governance regimes", value: regimes || "n/a" },
      {
        label: "Best strict_pre_event model",
        value: (best_strict.model || "n/a") + " (" + (best_strict.experiment || "n/a") + ")"
      },
      {
        label: "Best overall model",
        value: (best_overall.model || "n/a") + " (" + (best_overall.experiment || "n/a") + ")"
      }
    ];

    cards.forEach(function (c) {
      var card = el("div", "metric-card");
      card.appendChild(el("p", "metric-card-label", c.label));
      card.appendChild(el("p", "metric-card-value", c.value));
      mount.appendChild(card);
    });
  }

  // --- orbit canvas -------------------------------------------------------
  function renderOrbitSample(data) {
    var mount = $("orbit-sample-mount");
    if (!mount) {
      return;
    }
    var records = (data && data.records) || [];
    if (records.length === 0) {
      setStatus(mount, "info", "No orbit-sample records in this demo dataset.");
      return;
    }
    mount.innerHTML = "";

    var width = 720;
    var height = 480;
    var canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    canvas.className = "orbit-canvas";
    canvas.setAttribute(
      "aria-label",
      "Two-dimensional orbit sample scatter from the 1000-satellite simulation."
    );
    mount.appendChild(canvas);

    var ctx = canvas.getContext("2d");
    if (!ctx) {
      setStatus(mount, "error", "Browser canvas context unavailable.");
      return;
    }

    ctx.fillStyle = "#0a1628";
    ctx.fillRect(0, 0, width, height);

    var maxAbs = 0;
    for (var i = 0; i < records.length; i++) {
      var r = records[i];
      var ax = Math.abs(r.x_km || 0);
      var ay = Math.abs(r.y_km || 0);
      if (ax > maxAbs) {
        maxAbs = ax;
      }
      if (ay > maxAbs) {
        maxAbs = ay;
      }
    }
    if (maxAbs <= EARTH_RADIUS_KM) {
      maxAbs = EARTH_RADIUS_KM * 1.2;
    } else {
      maxAbs = maxAbs * 1.05;
    }

    var cx = width / 2;
    var cy = height / 2;
    var scale = Math.min(width, height) / 2 / maxAbs;

    // axes
    ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, cy);
    ctx.lineTo(width, cy);
    ctx.moveTo(cx, 0);
    ctx.lineTo(cx, height);
    ctx.stroke();

    // earth reference circle (dashed)
    ctx.strokeStyle = "#22d3ee";
    ctx.lineWidth = 1.2;
    if (typeof ctx.setLineDash === "function") {
      ctx.setLineDash([4, 4]);
    }
    ctx.beginPath();
    ctx.arc(cx, cy, EARTH_RADIUS_KM * scale, 0, Math.PI * 2);
    ctx.stroke();
    if (typeof ctx.setLineDash === "function") {
      ctx.setLineDash([]);
    }

    // points
    var ops = {};
    for (var j = 0; j < records.length; j++) {
      var p = records[j];
      var x = cx + (p.x_km || 0) * scale;
      var y = cy - (p.y_km || 0) * scale;
      var op = p.operator || "unknown";
      var color = operatorColor(op);
      ops[op] = color;
      ctx.fillStyle = color;
      ctx.globalAlpha = 0.65;
      ctx.beginPath();
      ctx.arc(x, y, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1.0;

    // axis labels
    ctx.fillStyle = "#94a3b8";
    ctx.font = "12px ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif";
    ctx.fillText("x_km", width - 40, cy - 6);
    ctx.fillText("y_km", cx + 6, 14);
    ctx.fillText(
      "1500-record sample, Earth radius reference dashed",
      10,
      height - 10
    );

    // legend below canvas
    var legend = el("div", "orbit-legend");
    var ordered = Object.keys(ops).sort();
    ordered.forEach(function (op) {
      var item = el("span", "legend-item");
      var dot = el("span", "legend-dot");
      dot.style.background = ops[op];
      item.appendChild(dot);
      item.appendChild(el("span", "legend-label", op));
      legend.appendChild(item);
    });
    mount.appendChild(legend);

    var summary = el("p", "demo-status demo-status-info");
    summary.textContent =
      "Sample size: " +
      records.length +
      " orbit states from the 1000-satellite scenario. Projection is research-grade visualization only.";
    mount.appendChild(summary);
  }

  // --- conjunction table --------------------------------------------------
  function renderConjunctionTable(data) {
    var mount = $("conjunction-table-mount");
    if (!mount) {
      return;
    }
    var records = (data && data.records) || [];
    if (records.length === 0) {
      setStatus(mount, "info", "No conjunction-screening candidates in this demo dataset.");
      return;
    }
    mount.innerHTML = "";

    var sorted = records.slice().sort(function (a, b) {
      return (b.risk_proxy || 0) - (a.risk_proxy || 0);
    });
    var top = sorted.slice(0, 25);

    var note = el("p", "demo-status demo-status-info");
    note.textContent =
      "Top 25 of " +
      records.length +
      " curated screening candidates, ranked by bounded risk proxy. Research-grade, not operational alerts.";
    mount.appendChild(note);

    var wrap = el("div", "table-wrap");
    var table = el("table", "compact-table");
    var thead = el("thead");
    var headRow = el("tr");
    [
      "Time (UTC)",
      "Sat 1",
      "Sat 2",
      "Operators",
      "Miss dist (km)",
      "Rel velocity (km/s)",
      "Altitude mean (km)",
      "Risk proxy"
    ].forEach(function (h) {
      headRow.appendChild(el("th", null, h));
    });
    thead.appendChild(headRow);
    table.appendChild(thead);

    var tbody = el("tbody");
    top.forEach(function (r) {
      var tr = el("tr");
      tr.appendChild(el("td", null, r.timestamp_utc || ""));
      tr.appendChild(el("td", null, r.sat_1 || ""));
      tr.appendChild(el("td", null, r.sat_2 || ""));
      tr.appendChild(
        el("td", null, (r.operator_1 || "?") + " / " + (r.operator_2 || "?"))
      );
      tr.appendChild(el("td", "num", fmtNumber(r.miss_distance_km, 2)));
      tr.appendChild(el("td", "num", fmtNumber(r.relative_velocity_km_s, 2)));
      tr.appendChild(el("td", "num", fmtNumber(r.altitude_mean_km, 1)));
      tr.appendChild(el("td", "num", fmtNumber(r.risk_proxy, 3)));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    mount.appendChild(wrap);
  }

  // --- policy comparison --------------------------------------------------
  function renderPolicySummary(data) {
    var mount = $("policy-comparison-mount");
    if (!mount) {
      return;
    }
    var records = (data && data.records) || [];
    if (records.length === 0) {
      setStatus(mount, "info", "No policy summary records in this demo dataset.");
      return;
    }
    mount.innerHTML = "";

    var byRegime = {};
    records.forEach(function (r) {
      byRegime[r.regime] = r;
    });
    var regimes = ["R0", "R1", "R2"].filter(function (rg) {
      return byRegime[rg];
    });

    var metrics = [
      { key: "unresolved_action_rate", label: "Unresolved-action rate", fmt: "pct" },
      { key: "mean_residual_risk_proxy", label: "Mean residual risk proxy", fmt: "num3" },
      { key: "mean_mitigation_effectiveness", label: "Mean mitigation effectiveness", fmt: "num3" },
      { key: "mean_coordination_load_proxy", label: "Mean coordination load proxy", fmt: "num3" },
      { key: "burden_share_top1", label: "Top-1 operator burden share", fmt: "pct" },
      { key: "burden_mismatch_index", label: "Burden mismatch index (lower is better)", fmt: "num3" }
    ];

    metrics.forEach(function (m) {
      var values = regimes.map(function (rg) {
        return byRegime[rg][m.key];
      });
      var maxVal = Math.max.apply(
        null,
        values.map(function (v) {
          return Math.abs(typeof v === "number" ? v : 0);
        })
      );
      if (maxVal === 0) {
        maxVal = 1;
      }

      var section = el("div", "policy-metric");
      section.appendChild(el("h4", "policy-metric-title", m.label));
      regimes.forEach(function (rg, idx) {
        var v = values[idx];
        var displayVal =
          m.fmt === "pct" ? fmtPct(v) : fmtNumber(v, 3);
        var row = el("div", "bar-chart-row");
        row.appendChild(el("span", "bar-label", rg));
        var track = el("div", "bar-track");
        var fill = el("div", "bar-fill bar-fill-" + rg.toLowerCase());
        var pct = Math.max(0, Math.min(100, (Math.abs(v || 0) / maxVal) * 100));
        fill.style.width = pct.toFixed(1) + "%";
        track.appendChild(fill);
        row.appendChild(track);
        row.appendChild(el("span", "bar-value", displayVal));
        section.appendChild(row);
      });
      mount.appendChild(section);
    });

    var note = el("p", "demo-status demo-status-info");
    note.textContent =
      "Bars are scaled per metric (max value = 100%). Comparisons are research-grade, not regulatory recommendations.";
    mount.appendChild(note);
  }

  // --- operator burden ----------------------------------------------------
  function renderOperatorBurden(data) {
    var mount = $("operator-burden-mount");
    if (!mount) {
      return;
    }
    var records = (data && data.records) || [];
    if (records.length === 0) {
      setStatus(mount, "info", "No operator burden records in this demo dataset.");
      return;
    }
    mount.innerHTML = "";

    var wrap = el("div", "table-wrap");
    var table = el("table", "compact-table");
    var thead = el("thead");
    var headRow = el("tr");
    [
      "Regime",
      "Operator",
      "Event exposure",
      "Assigned",
      "Completed",
      "Unresolved",
      "Burden share",
      "Penalty total"
    ].forEach(function (h) {
      headRow.appendChild(el("th", null, h));
    });
    thead.appendChild(headRow);
    table.appendChild(thead);

    var tbody = el("tbody");
    records.forEach(function (r) {
      var tr = el("tr");
      tr.appendChild(el("td", null, r.regime || ""));
      var opCell = el("td", null);
      var dot = el("span", "legend-dot");
      dot.style.background = operatorColor(r.operator);
      opCell.appendChild(dot);
      var label = el("span", "legend-label", r.operator || "");
      opCell.appendChild(label);
      tr.appendChild(opCell);
      tr.appendChild(el("td", "num", fmtNumber(r.event_exposure_count)));
      tr.appendChild(el("td", "num", fmtNumber(r.assigned_required_actions)));
      tr.appendChild(el("td", "num", fmtNumber(r.completed_actions)));
      tr.appendChild(el("td", "num", fmtNumber(r.unresolved_actions)));
      tr.appendChild(el("td", "num", fmtPct(r.burden_share)));
      tr.appendChild(el("td", "num", fmtNumber(r.penalty_total, 3)));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    mount.appendChild(wrap);

    var note = el("p", "demo-status demo-status-info");
    note.textContent =
      "Penalty totals apply to R2 only (fairness-aware enforcement). Research-grade simulation outputs.";
    mount.appendChild(note);
  }

  // --- AI triage ----------------------------------------------------------
  function renderAITriage(data) {
    var mount = $("ai-triage-mount");
    if (!mount) {
      return;
    }
    var records = (data && data.records) || [];
    if (records.length === 0) {
      setStatus(mount, "info", "No AI triage records in this demo dataset.");
      return;
    }
    mount.innerHTML = "";

    var top = records.slice(0, 25);
    var note = el("p", "demo-status demo-status-info");
    note.textContent =
      "Top 25 of " +
      records.length +
      " curated triage rows, ranked by predicted unresolved-action probability. Decision support for analyst review only.";
    mount.appendChild(note);

    var wrap = el("div", "table-wrap");
    var table = el("table", "compact-table");
    var thead = el("thead");
    var headRow = el("tr");
    [
      "Experiment",
      "Model",
      "Predicted probability",
      "Threshold",
      "Predicted",
      "Actual",
      "Event id"
    ].forEach(function (h) {
      headRow.appendChild(el("th", null, h));
    });
    thead.appendChild(headRow);
    table.appendChild(thead);

    var tbody = el("tbody");
    top.forEach(function (r) {
      var tr = el("tr");
      tr.appendChild(el("td", null, r.experiment || ""));
      tr.appendChild(el("td", null, r.model || ""));
      tr.appendChild(el("td", "num", fmtPct(r.y_proba, 1)));
      tr.appendChild(el("td", "num", fmtNumber(r.threshold, 2)));
      tr.appendChild(el("td", "num", fmtNumber(r.y_pred)));
      tr.appendChild(el("td", "num", fmtNumber(r.y_true)));
      tr.appendChild(el("td", "mono", r.event_id || ""));
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    wrap.appendChild(table);
    mount.appendChild(wrap);
  }

  // --- main ---------------------------------------------------------------
  function loadInto(url, mountId, render) {
    var mount = $(mountId);
    return loadJson(url)
      .then(function (data) {
        try {
          render(data);
        } catch (err) {
          // surface render errors clearly without breaking other sections
          if (window.console && window.console.error) {
            window.console.error("Render error for " + url + ":", err);
          }
          setStatus(
            mount,
            "error",
            "Render error for " + url + ". The demo data may be in an unexpected format."
          );
        }
      })
      .catch(function (err) {
        if (window.console && window.console.error) {
          window.console.error("Demo data load failed:", url, err);
        }
        setStatus(
          mount,
          "error",
          "Demo data unavailable for " + url + ". The static site may be missing this curated file."
        );
      });
  }

  function init() {
    loadInto(FILES.scenarioSummary, "scenario-summary-mount", renderScenarioSummary);
    loadInto(FILES.orbitSample, "orbit-sample-mount", renderOrbitSample);
    loadInto(FILES.conjunctionEvents, "conjunction-table-mount", renderConjunctionTable);
    loadInto(FILES.policySummary, "policy-comparison-mount", renderPolicySummary);
    loadInto(FILES.operatorBurden, "operator-burden-mount", renderOperatorBurden);
    loadInto(FILES.aiTriage, "ai-triage-mount", renderAITriage);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
