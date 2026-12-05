/* AoC Coach — day breakdown renderer.
 * Reads the JSON in #coach-data and builds the page. No dependencies, works offline.
 * Themes only change CSS; the markup and class names below are the theme contract. */
(function () {
  "use strict";
  var data = JSON.parse(document.getElementById("coach-data").textContent);
  var app = document.getElementById("app");

  function h(tag, attrs, kids) {
    var el = document.createElement(tag);
    if (attrs) for (var k in attrs) {
      if (k === "text") el.textContent = attrs[k];
      else if (k === "class") el.className = attrs[k];
      else el.setAttribute(k, attrs[k]);
    }
    (kids || []).forEach(function (c) { if (c) el.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return el;
  }
  function pad(n) { return String(n).padStart(2, "0"); }
  function section(key, label, fig, body) {
    return h("section", { class: "block block--" + key }, [
      h("header", { class: "block__head" }, [
        fig ? h("span", { class: "block__fig", text: fig }) : null,
        h("h2", { class: "block__label", text: label })
      ]),
      h("div", { class: "block__body" }, body)
    ]);
  }

  var m = data.meta;
  var stateText = { solved: "Solved", in_progress: "In progress", not_started: "Not started" };

  /* ---- masthead ---- */
  var parts = h("ul", { class: "parts" }, data.parts.map(function (p) {
    return h("li", { class: "part part--" + p.state }, [
      h("span", { class: "part__name", text: "Part " + p.part }),
      h("span", { class: "part__state", text: stateText[p.state] || p.state }),
      p.hint_max > 0 ? h("span", { class: "part__hint", text: "hints ≤ L" + p.hint_max }) : h("span", { class: "part__hint", text: "no hints" })
    ]);
  }));
  app.appendChild(h("header", { class: "masthead" }, [
    h("p", { class: "eyebrow", text: "Advent of Code " + m.year + " · Day " + pad(m.day) }),
    h("h1", { class: "title", text: m.title }),
    h("div", { class: "meta" }, [
      h("span", { class: "chip chip--lang", text: m.language }),
      m.sample ? h("span", { class: "chip chip--sample", text: "sample data" }) : null,
      parts
    ])
  ]));

  var main = h("main", { class: "layout" });
  var primary = h("div", { class: "col col--primary" });
  var aside = h("aside", { class: "col col--aside" });
  main.appendChild(primary); main.appendChild(aside);
  app.appendChild(main);

  /* ---- understanding ---- */
  primary.appendChild(section("understanding", "In your words", "§1", [
    h("p", { class: "understanding", text: data.understanding })
  ]));

  /* ---- pipeline ---- */
  primary.appendChild(section("pipeline", "Breakdown", "§2", [
    h("ol", { class: "pipeline" }, data.pipeline.map(function (s, i) {
      return h("li", { class: "step" }, [
        h("span", { class: "step__n", text: String(i + 1) }),
        h("span", { class: "step__name", text: s.step }),
        h("span", { class: "step__detail", text: s.detail })
      ]);
    }))
  ]));

  /* ---- example grid with BFS frontier ---- */
  if (data.example && data.example.kind === "grid") {
    var rows = data.example.rows, H = rows.length, W = rows[0].length;
    var start, goal, dist = [];
    for (var y = 0; y < H; y++) { dist.push([]); for (var x = 0; x < W; x++) {
      dist[y].push(-1);
      if (rows[y][x] === "S") start = [y, x];
      if (rows[y][x] === "E") goal = [y, x];
    } }
    var prev = {}, q = [start], head = 0; dist[start[0]][start[1]] = 0;
    while (head < q.length) {
      var c = q[head++];
      [[1,0],[-1,0],[0,1],[0,-1]].forEach(function (d) {
        var ny = c[0] + d[0], nx = c[1] + d[1];
        if (ny < 0 || nx < 0 || ny >= H || nx >= W || rows[ny][nx] === "#" || dist[ny][nx] >= 0) return;
        dist[ny][nx] = dist[c[0]][c[1]] + 1; prev[ny + "," + nx] = c; q.push([ny, nx]);
      });
    }
    var maxD = 0; dist.forEach(function (r) { r.forEach(function (d) { if (d > maxD) maxD = d; }); });
    var goalD = goal ? dist[goal[0]][goal[1]] : -1;
    var onPath = {};
    if (goalD >= 0) { var p = goal; while (p) { onPath[p[0] + "," + p[1]] = true; p = prev[p[0] + "," + p[1]]; } }

    var gridEl = h("div", { class: "grid-viz", role: "img", "aria-label": "Example grid " + W + " by " + H });
    gridEl.style.gridTemplateColumns = "repeat(" + W + ", var(--cell,30px))";
    var cells = [];
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
      var ch = rows[y][x];
      var cls = "cell " + (ch === "#" ? "cell--wall" : ch === "S" ? "cell--start" : ch === "E" ? "cell--goal" : "cell--open");
      var el = h("div", { class: cls, text: ch === "S" || ch === "E" ? ch : "" });
      cells.push({ el: el, d: dist[y][x], ch: ch, path: !!onPath[y + "," + x] });
      gridEl.appendChild(el);
    }
    var slider = h("input", { type: "range", min: "0", max: String(maxD), value: String(maxD), "aria-label": "Frontier step" });
    var readout = h("span", { class: "readout" });
    var play = h("button", { class: "btn", type: "button", text: "▶ Play" });
    function paint(k) {
      cells.forEach(function (c) {
        if (c.ch === "#") return;
        var seen = c.d >= 0 && c.d <= k;
        c.el.classList.toggle("is-seen", seen);
        c.el.classList.toggle("is-frontier", c.d === k);
        c.el.classList.toggle("is-path", seen && k >= goalD && c.path);
        c.el.style.setProperty("--t", c.d >= 0 ? (c.d / Math.max(maxD, 1)).toFixed(3) : "0");
        if (c.ch !== "S" && c.ch !== "E") c.el.textContent = seen ? String(c.d) : "";
      });
      readout.textContent = "step " + k + " / " + maxD + (k >= goalD && goalD >= 0 ? " · E reached in " + goalD : "");
    }
    var timer = null;
    play.addEventListener("click", function () {
      if (timer) { clearInterval(timer); timer = null; play.textContent = "▶ Play"; return; }
      var k = Number(slider.value) >= maxD ? 0 : Number(slider.value);
      play.textContent = "❚❚ Pause";
      timer = setInterval(function () {
        slider.value = String(k); paint(k);
        if (++k > maxD) { clearInterval(timer); timer = null; play.textContent = "▶ Play"; }
      }, 260);
    });
    slider.addEventListener("input", function () { paint(Number(slider.value)); });
    // ?step=N opens the animation at step N (handy for links and screenshots)
    var startStep = Number(new URLSearchParams(location.search).get("step"));
    var initial = isFinite(startStep) && location.search.indexOf("step=") >= 0 ? Math.max(0, Math.min(maxD, startStep)) : maxD;
    slider.value = String(initial);
    paint(initial);
    primary.appendChild(section("example", data.example.caption || "Example", "Fig. 1", [
      h("figure", { class: "figure" }, [
        h("div", { class: "figure__frame" }, [gridEl]),
        h("div", { class: "controls" }, [play, slider, readout]),
        h("ul", { class: "legend" }, [
          h("li", { class: "legend__item legend__item--wall", text: "wall" }),
          h("li", { class: "legend__item legend__item--seen", text: "explored (moves from S)" }),
          h("li", { class: "legend__item legend__item--frontier", text: "current frontier" }),
          h("li", { class: "legend__item legend__item--path", text: "a shortest route" })
        ])
      ])
    ]));
  }

  /* ---- aside: ladder ---- */
  var used = data.ladder.used;
  aside.appendChild(section("ladder", "Hint ladder", "§3", [
    h("ol", { class: "ladder" }, data.ladder.levels.slice().reverse().map(function (l) {
      var n = Number(l.id.slice(1));
      return h("li", { class: "rung" + (n <= used ? " rung--used" : "") + (n === used ? " rung--top" : "") }, [
        h("span", { class: "rung__id", text: l.id }),
        h("span", { class: "rung__name", text: l.name })
      ]);
    })),
    h("p", { class: "ladder__note", text: "Highest hint used: L" + used + " · " + data.ladder.levels[used].name })
  ]));

  /* ---- aside: edge cases ---- */
  aside.appendChild(section("edges", "Edge cases", "§4", [
    h("ul", { class: "checks" }, data.edge_cases.map(function (e) {
      return h("li", { class: "check" + (e.checked ? " check--done" : "") }, [
        h("span", { class: "check__box", "aria-hidden": "true", text: e.checked ? "✓" : "" }),
        h("span", { class: "check__text", text: e.text }),
        h("span", { class: "sr", text: e.checked ? "(handled)" : "(open)" })
      ]);
    }))
  ]));

  /* ---- aside: concepts ---- */
  aside.appendChild(section("concepts", "Concepts", "§5", [
    h("ul", { class: "tags" }, data.concepts.map(function (c) {
      return h("li", { class: "tag tag--" + c.status }, [
        h("span", { class: "tag__name", text: c.name }),
        h("span", { class: "tag__status", text: c.status })
      ]);
    }))
  ]));

  /* ---- language notes ---- */
  if (data.language_notes && data.language_notes.length) {
    primary.appendChild(section("lang", m.language + " notes", "§6", [
      h("ul", { class: "notes" }, data.language_notes.map(function (n) { return h("li", { class: "note", text: n }); }))
    ]));
  }

  /* ---- review and lessons (optional, from the day's wrap-up) ---- */
  if (data.review && data.review.length) {
    primary.appendChild(section("review", "Review", "§7", [
      h("ul", { class: "notes" }, data.review.map(function (n) { return h("li", { class: "note", text: n }); }))
    ]));
  }
  if (data.lessons && data.lessons.length) {
    primary.appendChild(section("lessons", "What I learned", "§8", [
      h("ul", { class: "notes" }, data.lessons.map(function (n) { return h("li", { class: "note", text: n }); }))
    ]));
  }

  app.appendChild(h("footer", { class: "colophon" }, [
    h("p", { text: "Made by AoC Coach from your notes and the example input. No puzzle text included. Generated " + m.generated + "." })
  ]));
})();
