/* AoC Coach — progress page renderer. Same theme contract as day.js plus the .cal* / .stat* classes,
 * which are styled from theme variables in template/progress.html, so every theme works unchanged. */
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
  function section(key, label, fig, body) {
    return h("section", { class: "block block--" + key }, [
      h("header", { class: "block__head" }, [
        fig ? h("span", { class: "block__fig", text: fig }) : null,
        h("h2", { class: "block__label", text: label })
      ]),
      h("div", { class: "block__body" }, body)
    ]);
  }
  var RUNG = ["Clarify", "Nudge", "Name it", "Pseudocode", "Skeleton", "Solution"];

  /* ---- gather ---- */
  var years = {}, partsSolved = 0, daysTouched = 0, rungCounts = [0, 0, 0, 0, 0, 0], noHintParts = 0;
  data.repos.forEach(function (r) {
    Object.keys(r.days).forEach(function (key) {
      var y = key.split("/")[0], d = Number(key.split("/")[1]);
      years[y] = years[y] || {};
      years[y][d] = years[y][d] || {};
      var e = r.days[key];
      years[y][d][r.label] = e;
      daysTouched++;
      var solved = e.solved || {}, hints = e.hints || {};
      Object.keys(solved).forEach(function (p) {
        partsSolved++;
        if (hints[p] === undefined) noHintParts++; else rungCounts[hints[p]]++;
      });
    });
  });
  var known = data.concepts.filter(function (c) { return c.status === "known"; }).length;

  /* ---- masthead ---- */
  app.appendChild(h("header", { class: "masthead" }, [
    h("p", { class: "eyebrow", text: ["AoC Coach"].concat(Object.keys(years).sort().reverse()).join(" · ") }),
    h("h1", { class: "title", text: data.meta.title }),
    h("div", { class: "meta" }, data.meta.languages.map(function (l) { return h("span", { class: "chip chip--lang", text: l }); }))
  ]));

  var main = h("main", { class: "layout" });
  var primary = h("div", { class: "col col--primary" });
  var aside = h("aside", { class: "col col--aside" });
  main.appendChild(primary); main.appendChild(aside); app.appendChild(main);

  /* ---- stats ---- */
  primary.appendChild(section("stats", "At a glance", "§1", [
    h("dl", { class: "stats" }, [
      ["parts solved", partsSolved], ["days worked on", daysTouched],
      ["solved with no hints", noHintParts], ["concepts known", known]
    ].map(function (s) {
      return h("div", { class: "stat" }, [h("dt", { class: "stat__label", text: s[0] }), h("dd", { class: "stat__value", text: String(s[1]) })]);
    }))
  ]));

  /* ---- calendars ---- */
  Object.keys(years).sort().reverse().forEach(function (y, i) {
    var total = Number(y) >= 2025 ? 12 : 25;
    var langs = data.meta.languages;
    var grid = h("ol", { class: "cal" });
    grid.style.setProperty("--cal-cols", total === 12 ? "6" : "5");
    for (var d = 1; d <= total; d++) {
      var entry = years[y][d] || {};
      var marks = langs.map(function (l) {
        var e = entry[l];
        if (!e) return h("span", { class: "cal__mark cal__mark--none", title: l + ": not started", text: "" });
        var s = Object.keys(e.solved || {}).length;
        var hmax = Math.max.apply(null, [-1].concat(Object.values(e.hints || {})));
        var cls = s >= 2 ? "both" : s === 1 ? "one" : "touched";
        return h("span", {
          class: "cal__mark cal__mark--" + cls,
          title: l + ": " + (s >= 2 ? "both parts" : s === 1 ? "part 1" : "in progress") + (hmax >= 0 ? " · hints ≤ L" + hmax : " · no hints"),
          "data-rung": hmax >= 0 ? String(hmax) : "none"
        });
      });
      grid.appendChild(h("li", { class: "cal__day" + (Object.keys(entry).length ? " is-active" : "") }, [
        h("span", { class: "cal__n", text: String(d) }), h("span", { class: "cal__marks" }, marks)
      ]));
    }
    primary.appendChild(section("cal", y, "Fig. " + (i + 1), [
      grid,
      h("ul", { class: "legend" }, [
        h("li", { class: "legend__item cal-legend cal-legend--both", text: "both parts" }),
        h("li", { class: "legend__item cal-legend cal-legend--one", text: "part 1" }),
        h("li", { class: "legend__item cal-legend cal-legend--touched", text: "in progress / on disk" }),
        h("li", { class: "legend__item cal-legend cal-legend--hint", text: "dot = hints used" })
      ]),
      langs.length > 1 ? h("p", { class: "cal__key", text: "Squares, left to right: " + langs.join(", ") }) : null
    ]));
  });
  if (!Object.keys(years).length) {
    primary.appendChild(section("cal", "Calendar", "Fig. 1", [h("p", { class: "understanding", text: "No days yet. They show up here as soon as a day folder exists." })]));
  }

  /* ---- hints used ---- */
  var maxC = Math.max.apply(null, rungCounts.concat([noHintParts, 1]));
  var bars = [["no hints", noHintParts, "solved without hints"]].concat(rungCounts.map(function (c, i) { return ["L" + i, c, RUNG[i]]; }));
  aside.appendChild(section("hints", "Hints used", "§2", [
    h("ul", { class: "bars" }, bars.map(function (b) {
      var bar = h("span", { class: "bar__fill" });
      bar.style.width = (b[1] / maxC * 100).toFixed(1) + "%";
      return h("li", { class: "bar" }, [
        h("span", { class: "bar__id", text: b[0] }),
        h("span", { class: "bar__track" }, [bar]),
        h("span", { class: "bar__n", text: String(b[1]) })
      ]);
    })),
    h("p", { class: "ladder__note", text: "Highest rung per solved part." })
  ]));

  /* ---- concepts ---- */
  aside.appendChild(section("concepts", "Concepts", "§3", [
    data.concepts.length
      ? h("ul", { class: "tags" }, data.concepts.map(function (c) {
          return h("li", { class: "tag tag--" + c.status }, [h("span", { class: "tag__name", text: c.name }), h("span", { class: "tag__status", text: c.status })]);
        }))
      : h("p", { class: "ladder__note", text: "The concept log fills up as you solve (.coach/concepts.md)." })
  ]));

  app.appendChild(h("footer", { class: "colophon" }, [
    h("p", { text: "Made by AoC Coach from .coach/state.json, your day folders and concepts.md. Generated " + data.meta.generated + "." })
  ]));
})();
