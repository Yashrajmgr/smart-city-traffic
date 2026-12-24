/*
 * Smart City Traffic Management System - frontend
 * Plain JavaScript: fetches results from the Flask API and draws the graph with SVG.
 * No algorithm runs here; all DAA algorithms run in Python on the server.
 */
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const ANIMATION_DELAY_MS = 550;

const state = {
  city: null,          // data from /api/graph
  algorithms: {},      // key -> info from /api/algorithms
  graphs: {},          // section name -> graph view object
  traversalTimers: [], // setTimeout ids for the BFS/DFS animation
};

/* ======================================================================
   Helpers
   ====================================================================== */
function $(id) {
  return document.getElementById(id);
}

function escapeHtml(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatNumber(value) {
  return String(Number(Number(value).toFixed(2)));
}

/* Call the API and return the JSON. Throws an Error with a friendly message. */
async function apiRequest(url, options) {
  let response;
  try {
    response = await fetch(url, options);
  } catch (networkError) {
    throw new Error("Cannot reach the server. Make sure the Flask app (python app.py) is still running.");
  }

  let data = null;
  try {
    data = await response.json();
  } catch (parseError) {
    data = null;
  }

  if (!response.ok) {
    const message = data && data.error ? data.error : "Request failed (HTTP " + response.status + ").";
    throw new Error(message);
  }
  if (data === null) {
    throw new Error("The server sent an unexpected response.");
  }
  return data;
}

function postJson(url, body) {
  return apiRequest(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

function showMessage(elementId, text, type) {
  const box = $(elementId);
  box.textContent = text;
  box.className = "message message-" + type;
  box.hidden = false;
}

function hideMessage(elementId) {
  $(elementId).hidden = true;
}

/* Disable a form's button while a request is running. */
async function withBusyButton(form, task) {
  const button = form.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    await task();
  } finally {
    button.disabled = false;
  }
}

function fillSelect(select, names, selectedName) {
  select.innerHTML = "";
  names.forEach(function (name) {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name;
    if (name === selectedName) {
      option.selected = true;
    }
    select.appendChild(option);
  });
}

function roadById(roadId) {
  return state.city.roads.find(function (road) { return road.id === roadId; });
}

function roadName(road) {
  return road.source + " – " + road.destination;
}

/* ======================================================================
   Navigation (one section visible at a time, based on the URL hash)
   ====================================================================== */
const SECTIONS = ["dashboard", "network", "route", "traversal", "traffic", "optimization", "comparison"];

function showSection() {
  let name = window.location.hash.replace("#", "");
  if (SECTIONS.indexOf(name) === -1) {
    name = "dashboard";
  }
  SECTIONS.forEach(function (section) {
    $(section).hidden = section !== name;
  });
  document.querySelectorAll(".tab").forEach(function (tab) {
    tab.classList.toggle("active", tab.dataset.section === name);
  });
  window.scrollTo(0, 0);
}

/* ======================================================================
   SVG graph drawing
   ====================================================================== */
function svgElement(tag, attributes) {
  const element = document.createElementNS(SVG_NS, tag);
  Object.keys(attributes || {}).forEach(function (key) {
    element.setAttribute(key, attributes[key]);
  });
  return element;
}

function weightText(road, weightKey) {
  return weightKey === "travelTime" ? road.travelTime + " min" : road.distance + " km";
}

/* Draw the city graph inside a container and return a "view" used for highlighting. */
function drawGraph(containerId, weightKey) {
  const container = $(containerId);
  container.innerHTML = "";

  const svg = svgElement("svg", { viewBox: "0 0 1000 620", role: "img", "aria-label": "City road network graph" });
  const edgeLayer = svgElement("g", {});
  const nodeLayer = svgElement("g", {});
  svg.appendChild(edgeLayer);
  svg.appendChild(nodeLayer);

  const position = {};
  state.city.intersections.forEach(function (node) {
    position[node.name] = node;
  });

  const view = { svg: svg, edges: {}, nodes: {} };

  // Roads (edges) with a weight label at the midpoint.
  state.city.roads.forEach(function (road) {
    const a = position[road.source];
    const b = position[road.destination];
    const group = svgElement("g", { class: "edge" });
    group.appendChild(svgElement("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y }));

    const label = svgElement("g", { class: "edge-label", transform: "translate(" + (a.x + b.x) / 2 + "," + (a.y + b.y) / 2 + ")" });
    const rect = svgElement("rect", { y: -11, height: 22, rx: 5 });
    const text = svgElement("text", { "text-anchor": "middle", "dominant-baseline": "central" });
    label.appendChild(rect);
    label.appendChild(text);
    group.appendChild(label);

    const title = svgElement("title", {});
    title.textContent = road.id + ": " + roadName(road);
    group.appendChild(title);

    edgeLayer.appendChild(group);
    view.edges[road.id] = { group: group, rect: rect, text: text };
    setEdgeLabel(view, road.id, weightText(road, weightKey));
  });

  // Intersections (vertices) with name labels.
  state.city.intersections.forEach(function (node) {
    const group = svgElement("g", { class: "node", transform: "translate(" + node.x + "," + node.y + ")" });
    group.appendChild(svgElement("circle", { r: 15 }));
    const badge = svgElement("text", { class: "badge", "text-anchor": "middle", "dominant-baseline": "central" });
    group.appendChild(badge);

    // Labels go above nodes in the top half and below nodes in the bottom half,
    // unless the data file gives a labelPosition (used where a road line would cover the name).
    const position = node.labelPosition || (node.y < 300 ? "above" : "below");
    const labelAttributes = { class: "node-name", "text-anchor": "middle", x: 0, y: position === "above" ? -26 : 36 };
    if (position === "left" || position === "right") {
      labelAttributes["text-anchor"] = position === "left" ? "end" : "start";
      labelAttributes.x = position === "left" ? -24 : 24;
      labelAttributes.y = 5;
    }
    const name = svgElement("text", labelAttributes);
    name.textContent = node.name;
    group.appendChild(name);

    nodeLayer.appendChild(group);
    view.nodes[node.name] = { group: group, badge: badge };
  });

  container.appendChild(svg);
  return view;
}

function setEdgeLabel(view, roadId, text) {
  const edge = view.edges[roadId];
  edge.text.textContent = text;
  const width = text.length * 7.5 + 14;   // approximate text width in pixels
  edge.rect.setAttribute("x", -width / 2);
  edge.rect.setAttribute("width", width);
}

/* Remove all highlight classes and badges from a graph view. */
function resetGraph(view) {
  Object.keys(view.edges).forEach(function (roadId) {
    view.edges[roadId].group.setAttribute("class", "edge");
  });
  Object.keys(view.nodes).forEach(function (name) {
    view.nodes[name].group.setAttribute("class", "node");
    view.nodes[name].badge.textContent = "";
  });
}

function addEdgeClass(view, roadId, className) {
  view.edges[roadId].group.classList.add(className);
}

function addNodeClass(view, name, className) {
  view.nodes[name].group.classList.add(className);
}

/* ======================================================================
   Initial load
   ====================================================================== */
async function init() {
  window.addEventListener("hashchange", showSection);
  showSection();

  try {
    const results = await Promise.all([apiRequest("/api/graph"), apiRequest("/api/algorithms")]);
    state.city = results[0];
    results[1].algorithms.forEach(function (info) {
      state.algorithms[info.key] = info;
    });
  } catch (error) {
    showMessage("global-error", "Could not load the city data: " + error.message, "error");
    return;
  }

  renderDashboard();
  renderNetwork();
  renderAlgorithmInfo();
  renderComparison();
  setupRoute();
  setupTraversal();
  setupTraffic();
  setupMst();
}

/* ======================================================================
   Dashboard and City Road Network
   ====================================================================== */
function renderDashboard() {
  const stats = state.city.stats;
  $("stat-intersections").textContent = stats.intersection_count;
  $("stat-roads").textContent = stats.road_count;
  $("stat-length").textContent = formatNumber(stats.total_road_length);
  $("stat-algorithms").textContent = stats.algorithm_count;

  const list = $("dashboard-algorithms");
  list.innerHTML = "";
  Object.keys(state.algorithms).forEach(function (key) {
    const info = state.algorithms[key];
    const item = document.createElement("li");
    item.innerHTML = "<strong>" + escapeHtml(info.name) + "</strong>" +
      "<span class='muted small'>Time <code>" + escapeHtml(info.time) + "</code> &middot; Space <code>" +
      escapeHtml(info.space) + "</code></span>";
    list.appendChild(item);
  });
}

function renderNetwork() {
  $("net-v").textContent = state.city.stats.intersection_count;
  $("net-e").textContent = state.city.stats.road_count;

  state.graphs.network = drawGraph("graph-network", "distance");
  $("net-weight").addEventListener("change", function (event) {
    state.graphs.network = drawGraph("graph-network", event.target.value);
  });

  // Roads table
  const roadsBody = $("roads-table");
  roadsBody.innerHTML = "";
  state.city.roads.forEach(function (road) {
    const row = document.createElement("tr");
    row.innerHTML = "<td>" + escapeHtml(road.id) + "</td><td>" + escapeHtml(road.source) + "</td><td>" +
      escapeHtml(road.destination) + "</td><td class='num'>" + road.distance + "</td><td class='num'>" +
      road.travelTime + "</td><td class='num'>" + road.trafficLevel + "</td><td class='num'>" + road.capacity + "</td>";
    roadsBody.appendChild(row);
  });

  // Adjacency list table (neighbours in alphabetical order, same as the Python graph)
  const adjacencyBody = $("adjacency-table");
  adjacencyBody.innerHTML = "";
  state.city.intersections.forEach(function (node) {
    const neighbours = [];
    state.city.roads.forEach(function (road) {
      if (road.source === node.name) {
        neighbours.push({ name: road.destination, distance: road.distance });
      } else if (road.destination === node.name) {
        neighbours.push({ name: road.source, distance: road.distance });
      }
    });
    neighbours.sort(function (a, b) { return a.name < b.name ? -1 : 1; });
    const text = neighbours.map(function (n) { return escapeHtml(n.name) + " (" + n.distance + ")"; }).join(", ");
    const row = document.createElement("tr");
    row.innerHTML = "<td>" + escapeHtml(node.name) + "</td><td class='num'>" + neighbours.length + "</td><td>" + text + "</td>";
    adjacencyBody.appendChild(row);
  });
}

/* Fill every "How it works" list and complexity box from /api/algorithms. */
function renderAlgorithmInfo() {
  document.querySelectorAll("[data-steps]").forEach(function (list) {
    const info = state.algorithms[list.dataset.steps];
    list.innerHTML = info.steps.map(function (step) { return "<li>" + escapeHtml(step) + "</li>"; }).join("");
  });
  document.querySelectorAll("[data-complexity]").forEach(function (box) {
    const info = state.algorithms[box.dataset.complexity];
    box.innerHTML =
      "<div><span>Time complexity</span><code>" + escapeHtml(info.time) + "</code><p>" + escapeHtml(info.time_reason) + "</p></div>" +
      "<div><span>Space complexity</span><code>" + escapeHtml(info.space) + "</code><p>" + escapeHtml(info.space_reason) + "</p></div>";
  });
}

function renderComparison() {
  const body = $("comparison-body");
  const reasons = $("complexity-reasons");
  body.innerHTML = "";
  reasons.innerHTML = "";
  Object.keys(state.algorithms).forEach(function (key) {
    const info = state.algorithms[key];
    const row = document.createElement("tr");
    row.innerHTML = "<td>" + escapeHtml(info.name) + "</td><td>" + escapeHtml(info.purpose) + "</td><td>" +
      escapeHtml(info.input) + "</td><td>" + escapeHtml(info.output) + "</td><td><code>" + escapeHtml(info.time) +
      "</code></td><td><code>" + escapeHtml(info.space) + "</code></td>";
    body.appendChild(row);

    const card = document.createElement("div");
    card.className = "module-card reason-card";
    card.innerHTML = "<span class='module-tag'>" + escapeHtml(info.data_structure) + "</span><h3>" + escapeHtml(info.name) +
      "</h3><p><strong>Time " + escapeHtml(info.time) + ":</strong> " + escapeHtml(info.time_reason) +
      "<br><strong>Space " + escapeHtml(info.space) + ":</strong> " + escapeHtml(info.space_reason) + "</p>";
    reasons.appendChild(card);
  });
}

/* ======================================================================
   Shortest Route (Dijkstra)
   ====================================================================== */
function setupRoute() {
  const names = state.city.intersections.map(function (node) { return node.name; });
  fillSelect($("route-source"), names, "Central Square");
  fillSelect($("route-destination"), names, "Airport");
  state.graphs.route = drawGraph("graph-route", "distance");

  const closures = $("route-closures");
  closures.innerHTML = "";
  state.city.roads.forEach(function (road) {
    const label = document.createElement("label");
    label.innerHTML = "<input type='checkbox' value='" + escapeHtml(road.id) + "'> " +
      escapeHtml(road.id) + " &middot; " + escapeHtml(roadName(road));
    closures.appendChild(label);
  });

  $("route-form").addEventListener("submit", function (event) {
    event.preventDefault();
    withBusyButton(event.target, findRoute);
  });
}

async function findRoute() {
  const metric = $("route-metric").value;
  const closedRoads = Array.from($("route-closures").querySelectorAll("input:checked")).map(function (box) {
    return box.value;
  });

  hideMessage("route-message");
  $("route-summary").hidden = true;

  // Redraw so edge labels show the chosen weight, then mark closed roads.
  const view = drawGraph("graph-route", metric);
  state.graphs.route = view;
  closedRoads.forEach(function (roadId) { addEdgeClass(view, roadId, "is-closed"); });

  let result;
  try {
    result = await postJson("/api/dijkstra", {
      source: $("route-source").value,
      destination: $("route-destination").value,
      metric: metric,
      closed_roads: closedRoads,
    });
  } catch (error) {
    showMessage("route-message", error.message, "error");
    return;
  }

  renderDijkstraTable(result);

  if (!result.found) {
    showMessage("route-message", result.message, "warning");
    return;
  }

  // Highlight the shortest path on the graph.
  result.road_ids.forEach(function (roadId) { addEdgeClass(view, roadId, "is-path"); });
  result.path.forEach(function (name) { addNodeClass(view, name, "is-path"); });
  addNodeClass(view, result.source, "is-endpoint");
  addNodeClass(view, result.destination, "is-endpoint");

  if (result.message) {
    showMessage("route-message", result.message, "info");
  }

  $("route-out-source").textContent = result.source;
  $("route-out-destination").textContent = result.destination;
  $("route-out-distance").textContent = formatNumber(result.total_distance) + " km";
  $("route-out-time").textContent = formatNumber(result.total_travel_time) + " min";

  // Step-by-step route: stop, leg, stop, leg, ...
  const steps = $("route-steps");
  steps.innerHTML = "";
  result.path.forEach(function (name, index) {
    const stop = document.createElement("li");
    stop.className = "stop";
    stop.textContent = name;
    steps.appendChild(stop);
    if (index < result.legs.length) {
      const leg = result.legs[index];
      const legItem = document.createElement("li");
      legItem.className = "leg";
      legItem.textContent = "↓ " + leg.road_id + " · " + leg.distance + " km · " + leg.travelTime + " min";
      steps.appendChild(legItem);
    }
  });
  const total = document.createElement("li");
  total.className = "leg";
  total.innerHTML = "<strong>Minimised " + escapeHtml(result.metric_label.toLowerCase()) + ": " +
    formatNumber(result.total_cost) + " " + escapeHtml(result.unit) + "</strong> (" + result.legs.length + " roads)";
  steps.appendChild(total);

  $("route-summary").hidden = false;
}

function renderDijkstraTable(result) {
  $("route-table-note").textContent = "Vertices in the order Dijkstra finalised them (popped from the priority queue). " +
    "Unreachable vertices are shown with ∞.";
  $("route-cost-head").textContent = "Shortest " + result.metric_label.toLowerCase() + " (" + result.unit + ")";

  const onPath = {};
  (result.path || []).forEach(function (name) { onPath[name] = true; });

  const finalizedIndex = {};
  result.finalized_order.forEach(function (item, index) { finalizedIndex[item.vertex] = index + 1; });

  // Finalised vertices first (in order), then unreachable ones.
  const rows = result.distance_table.slice().sort(function (a, b) {
    const ia = finalizedIndex[a.vertex] || 1000;
    const ib = finalizedIndex[b.vertex] || 1000;
    return ia - ib;
  });

  const body = $("route-table-body");
  body.innerHTML = "";
  rows.forEach(function (row) {
    const tr = document.createElement("tr");
    if (onPath[row.vertex]) {
      tr.className = "is-highlight";
    }
    tr.innerHTML = "<td class='num'>" + (finalizedIndex[row.vertex] || "–") + "</td><td>" + escapeHtml(row.vertex) +
      "</td><td class='num'>" + (row.cost === null ? "∞" : formatNumber(row.cost)) + "</td><td>" +
      escapeHtml(row.previous === null ? "–" : row.previous) + "</td>";
    body.appendChild(tr);
  });
  $("route-table").hidden = false;
}

/* ======================================================================
   Graph Traversal (BFS / DFS)
   ====================================================================== */
function setupTraversal() {
  const names = state.city.intersections.map(function (node) { return node.name; });
  fillSelect($("traversal-start"), names, "Central Square");
  state.graphs.traversal = drawGraph("graph-traversal", "distance");

  $("traversal-form").addEventListener("submit", function (event) {
    event.preventDefault();
    withBusyButton(event.target, runTraversal);
  });
}

function stopTraversalAnimation() {
  state.traversalTimers.forEach(function (timer) { clearTimeout(timer); });
  state.traversalTimers = [];
}

async function runTraversal() {
  const algorithm = document.querySelector("input[name=traversal-algo]:checked").value;
  stopTraversalAnimation();
  hideMessage("traversal-message");
  $("traversal-summary").hidden = true;

  const view = state.graphs.traversal;
  resetGraph(view);

  let result;
  try {
    result = await postJson("/api/" + algorithm, { start: $("traversal-start").value });
  } catch (error) {
    showMessage("traversal-message", error.message, "error");
    return;
  }

  $("traversal-out-algo").textContent = result.algorithm;
  $("traversal-out-count").textContent = result.visited_count + " of " + result.total_intersections;
  if (!result.all_reachable) {
    showMessage("traversal-message", "Some intersections are not reachable from " + result.start + ".", "warning");
  }

  // Order chips (switched on one by one during the animation).
  const chips = $("traversal-order");
  chips.innerHTML = "";
  const chipElements = [];
  result.order.forEach(function (name, index) {
    if (index > 0) {
      const arrow = document.createElement("span");
      arrow.className = "arrow";
      arrow.textContent = "→";
      chips.appendChild(arrow);
    }
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.innerHTML = "<b>" + (index + 1) + "</b>" + escapeHtml(name);
    chips.appendChild(chip);
    chipElements.push(chip);
  });
  $("traversal-summary").hidden = false;

  renderTraversalTable(result);

  // Simple animation: visit one vertex every ANIMATION_DELAY_MS milliseconds.
  result.steps.forEach(function (step, index) {
    const timer = setTimeout(function () {
      Object.keys(view.nodes).forEach(function (name) { view.nodes[name].group.classList.remove("is-current"); });
      addNodeClass(view, step.vertex, "is-visited");
      addNodeClass(view, step.vertex, "is-current");
      view.nodes[step.vertex].badge.textContent = step.step;
      if (step.road_id) {
        addEdgeClass(view, step.road_id, "is-tree");
      }
      chipElements[index].classList.add("is-on");
    }, index * ANIMATION_DELAY_MS);
    state.traversalTimers.push(timer);
  });
}

function renderTraversalTable(result) {
  const isBfs = result.key === "bfs";
  $("traversal-table-note").textContent = isBfs
    ? "BFS level = number of roads from the start (queue order)."
    : "DFS depth = depth in the DFS tree (how many recursive calls deep).";
  $("traversal-level-head").textContent = isBfs ? "Level" : "Depth";

  const body = $("traversal-table-body");
  body.innerHTML = "";
  result.steps.forEach(function (step) {
    const tr = document.createElement("tr");
    const from = step.parent === null ? "– (start)" : step.parent + " via " + step.road_id;
    tr.innerHTML = "<td class='num'>" + step.step + "</td><td>" + escapeHtml(step.vertex) + "</td><td>" +
      escapeHtml(from) + "</td><td class='num'>" + step.level + "</td>";
    body.appendChild(tr);
  });
  $("traversal-table").hidden = false;

  const traceBox = $("dfs-trace-box");
  const trace = $("dfs-trace");
  trace.innerHTML = "";
  if (!isBfs) {
    result.trace.forEach(function (event) {
      const li = document.createElement("li");
      if (event.action === "visit") {
        li.textContent = "Visit " + event.vertex;
      } else {
        li.className = "backtrack";
        li.textContent = "Backtrack " + event.vertex + " → " + event.to;
      }
      trace.appendChild(li);
    });
  }
  traceBox.hidden = isBfs;
}

/* ======================================================================
   Traffic Management (Greedy)
   ====================================================================== */
function setupTraffic() {
  $("traffic-units").max = state.city.stats.road_count;
  state.graphs.traffic = drawGraph("graph-traffic", "distance");

  $("traffic-form").addEventListener("submit", function (event) {
    event.preventDefault();
    withBusyButton(event.target, runGreedy);
  });
}

async function runGreedy() {
  hideMessage("traffic-message");
  $("traffic-summary").hidden = true;

  // Check the input in the browser first (the server validates it again).
  const unitsText = $("traffic-units").value.trim();
  const maxUnits = state.city.stats.road_count;
  const units = Number(unitsText);
  if (unitsText === "" || !Number.isInteger(units) || units < 0 || units > maxUnits) {
    showMessage("traffic-message", "Traffic-control units must be a whole number from 0 to " + maxUnits + ".", "error");
    return;
  }

  let result;
  try {
    result = await apiRequest("/api/greedy?units=" + encodeURIComponent(units));
  } catch (error) {
    showMessage("traffic-message", error.message, "error");
    return;
  }

  $("traffic-out-units").textContent = result.units_available;
  $("traffic-out-used").textContent = result.units_used;
  $("traffic-out-over").textContent = result.over_capacity_count;
  $("traffic-summary").hidden = false;

  // Colour every road by congestion level; label = score (and unit number if allocated).
  const view = drawGraph("graph-traffic", "distance");
  state.graphs.traffic = view;
  result.roads.forEach(function (road) {
    addEdgeClass(view, road.road_id, "traffic-" + road.level.toLowerCase());
    let label = road.score.toFixed(2);
    if (road.assigned_unit !== null) {
      addEdgeClass(view, road.road_id, "has-unit");
      label = "#" + road.assigned_unit + " · " + label;
    }
    setEdgeLabel(view, road.road_id, label);
  });

  const body = $("traffic-table-body");
  body.innerHTML = "";
  result.roads.forEach(function (road) {
    const tr = document.createElement("tr");
    tr.className = road.assigned_unit !== null ? "is-highlight" : "is-muted";
    const allocation = road.assigned_unit !== null
      ? "<strong>Unit #" + road.assigned_unit + " allocated</strong>"
      : "No unit left &ndash; monitor";
    tr.innerHTML = "<td class='num'>" + road.step + "</td><td>" + escapeHtml(road.road_id) + " &middot; " +
      escapeHtml(roadName(road)) + "</td><td class='num'>" + road.trafficLevel + "</td><td class='num'>" +
      road.capacity + "</td><td class='num'>" + road.score.toFixed(2) + "</td><td><span class='level-badge level-" +
      escapeHtml(road.level) + "'>" + escapeHtml(road.level) + "</span></td><td>" + allocation + "</td>";
    body.appendChild(tr);
  });
  $("traffic-table-note").textContent = "Roads in the order the greedy algorithm selected them (highest congestion score first).";
  $("traffic-table").hidden = false;
}

/* ======================================================================
   Network Optimization (Prim's MST)
   ====================================================================== */
function setupMst() {
  const names = state.city.intersections.map(function (node) { return node.name; });
  fillSelect($("mst-start"), names, "Central Square");
  state.graphs.mst = drawGraph("graph-mst", "distance");

  $("mst-form").addEventListener("submit", function (event) {
    event.preventDefault();
    withBusyButton(event.target, runMst);
  });
}

async function runMst() {
  hideMessage("mst-message");
  $("mst-summary").hidden = true;
  $("optimization-box").hidden = true;

  const view = state.graphs.mst;
  resetGraph(view);

  let result;
  try {
    result = await apiRequest("/api/mst?start=" + encodeURIComponent($("mst-start").value));
  } catch (error) {
    showMessage("mst-message", error.message, "error");
    return;
  }

  if (result.message) {
    showMessage("mst-message", result.message, "warning");
  }

  // Selected edges in blue, all other roads faded and dashed.
  const selected = {};
  result.road_ids.forEach(function (roadId) { selected[roadId] = true; });
  Object.keys(view.edges).forEach(function (roadId) {
    addEdgeClass(view, roadId, selected[roadId] ? "is-path" : "is-faded");
  });
  Object.keys(view.nodes).forEach(function (name) { addNodeClass(view, name, "is-path"); });
  addNodeClass(view, result.start, "is-endpoint");

  $("mst-out-cost").textContent = formatNumber(result.total_cost) + " km";
  $("mst-out-edges").textContent = result.edge_count + " (V − 1 = " + result.expected_edge_count + ")";
  $("mst-summary").hidden = false;

  $("opt-original").textContent = formatNumber(result.original_total_cost);
  $("opt-mst").textContent = formatNumber(result.total_cost);
  $("opt-saving").textContent = formatNumber(result.saving);
  $("opt-percent").textContent = formatNumber(result.saving_percent) + "%";
  $("optimization-box").hidden = false;

  const body = $("mst-table-body");
  body.innerHTML = "";
  result.edges.forEach(function (edge) {
    const tr = document.createElement("tr");
    tr.innerHTML = "<td class='num'>" + edge.step + "</td><td>" + escapeHtml(edge.road_id) + "</td><td>" +
      escapeHtml(edge.from) + " → " + escapeHtml(edge.to) + "</td><td class='num'>" + edge.weight + "</td>";
    body.appendChild(tr);
  });
  const totalRow = document.createElement("tr");
  totalRow.className = "is-highlight";
  totalRow.innerHTML = "<td></td><td colspan='2'><strong>Total MST cost</strong></td><td class='num'><strong>" +
    formatNumber(result.total_cost) + "</strong></td>";
  body.appendChild(totalRow);
  $("mst-table-note").textContent = "Prim started at " + result.start + " and added the cheapest edge leaving the tree at each step.";
  $("mst-table").hidden = false;
}

document.addEventListener("DOMContentLoaded", init);
