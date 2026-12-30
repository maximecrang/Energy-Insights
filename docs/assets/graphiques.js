/* Graphiques interactifs. Règle de couleur : le gaz est orange, le pétrole anthracite. */
const C = { encre: "#0E1A24", gris: "#56636D", filet: "#E3E7EB", gaz: "#E07A1F", bleu: "#0B4F6C", petrole: "#3A4650", brume: "#B7C3CA" };
const petit = () => innerWidth < 700;
const nb = (x, d = 1) => x.toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
const D = window.DONNEES;

function mise(plus = {}) {
  const base = {
    font: { family: '"Schibsted Grotesk", system-ui, sans-serif', size: 13, color: C.gris },
    paper_bgcolor: "#fff", plot_bgcolor: "#fff", separators: ", ", dragmode: false,
    margin: { l: 44, r: 12, t: 16, b: 36 },
    hoverlabel: { bgcolor: C.encre, bordercolor: C.encre, font: { color: "#fff", family: '"Schibsted Grotesk", sans-serif' } },
    legend: { orientation: "h", x: 0, y: -0.1, yanchor: "top", font: { color: C.encre } },
  };
  const axe = { gridcolor: C.filet, zeroline: false, fixedrange: true, automargin: true };
  return { ...base, ...plus, xaxis: { ...axe, showgrid: false, ...plus.xaxis }, yaxis: { ...axe, ...plus.yaxis, title: { font: { size: 13 }, ...plus.yaxis?.title } } };
}

const COULEURS = { "Russie": "#8A979E", "États-Unis (GNL)": C.gaz, "Norvège": C.bleu, "Algérie": "#4C8D89",
  "Autres GNL (Qatar, Nigeria, autres)": "#B7C3C8", "Royaume-Uni": "#5E7F92", "Azerbaïdjan": "#CBD3D8", "Libye": "#DEE3E6" };

function flux(vue) {
  const traces = Object.keys(COULEURS).map(f => {
    const l = D.approvisionnement.filter(r => r.fournisseur === f);
    return { x: l.map(r => r.trimestre), y: l.map(r => +r.volume_bcm), name: f.replace(" (Qatar, Nigeria, autres)", ""),
      type: "scatter", mode: "lines", stackgroup: "g", groupnorm: vue ? "percent" : "", line: { width: 0.6, color: COULEURS[f] },
      fillcolor: COULEURS[f], hovertemplate: vue ? "%{y:.1f} %" : "%{y:.1f} Md m³" };
  });
  return [traces, mise({ hovermode: "x unified", hoverlabel: { bgcolor: "#fff", bordercolor: C.filet, font: { color: C.encre } },
    xaxis: { tickformat: "%Y", dtick: "M12", hoverformat: "%m/%Y" },
    yaxis: { title: { text: vue ? "% du total" : petit() ? "Md m³ par trimestre" : "Milliards de m³ par trimestre" }, range: vue ? [0, 100] : null } })];
}

function comparaison() {
  const l = [...D["parts-marche"]].sort((a, b) => a.part_2026_s1 - b.part_2026_s1);
  const y = l.map(r => r.fournisseur.replace(" (Qatar, Nigeria, autres)", ""));
  const barre = (cle, nom, couleur) => ({ type: "bar", orientation: "h", y, x: l.map(r => +r[cle]), name: nom, marker: { color: couleur },
    text: l.map(r => nb(+r[cle])), textposition: "outside", cliponaxis: false, textfont: { color: C.encre }, hovertemplate: "%{y} : %{x:.1f} %<extra>" + nom + "</extra>" });
  return [[barre("part_2026_s1", "S1 2026", C.gaz), barre("part_2021", "2021", C.brume)],
    mise({ barmode: "group", bargap: 0.28, legend: { orientation: "h", x: 0, y: 1.1, traceorder: "reversed", font: { color: C.encre } },
      margin: { l: 10, r: 36, t: 24, b: 28 }, xaxis: { showgrid: true, ticksuffix: " %" }, yaxis: { showgrid: false, tickfont: { color: C.encre } } })];
}

function prix(vue) {
  const serie = (l, d, p) => l.filter(r => r[p] !== "" && r[d] >= "2026-01-01").map(r => [r[d], +r[p]]);
  const trace = (s, nom, couleur, unite) => ({ x: s.map(p => p[0]), y: s.map(p => vue ? p[1] : p[1] / s[0][1] * 100), customdata: s.map(p => nb(p[1])),
    name: nom, type: "scatter", mode: "lines", line: { color: couleur, width: 2.5 },
    hovertemplate: (vue ? "" : "indice %{y:.0f}, ") + "%{customdata} " + unite });
  const gaz = trace(serie(D.ttf, "Date", "Close"), "Gaz (TTF)", C.gaz, "€/MWh");
  const brent = trace(serie(D.brent, "observation_date", "DCOILBRENTEU"), "Pétrole (Brent)", C.petrole, "$/baril");
  const evts = [["2026-02-28", "Guerre"], ["2026-03-18", "Ras Laffan"], ["2026-04-08", "Cessez-le-feu"], ["2026-09-01", "Reprise des attaques"], ["2026-11-03", "Élections US"]];
  return [vue === 1 ? [gaz] : vue === 2 ? [brent] : [gaz, brent], mise({ hovermode: "x unified", showlegend: !vue,
    hoverlabel: { bgcolor: "#fff", bordercolor: C.filet, font: { color: C.encre } },
    margin: { l: 44, r: 12, t: 20, b: 36 },
    xaxis: { tickvals: ["01", "03", "05", "07", "09", "11"].map(m => `2026-${m}-01`), ticktext: ["janv.", "mars", "mai", "juil.", "sept.", "nov."], hoverformat: "%d/%m/%Y" },
    yaxis: { title: { text: ["Indice, 2 janvier 2026 = 100", "€/MWh", "$ par baril"][vue] }, rangemode: vue ? "tozero" : "normal" },
    shapes: evts.map(e => ({ type: "line", x0: e[0], x1: e[0], yref: "paper", y0: 0, y1: 1, line: { color: C.brume, width: 1, dash: "dot" } })),
    annotations: evts.map(e => ({ x: e[0], y: e[0] > "2026-10" ? 0.01 : 1, yref: "paper", text: e[1], textangle: -90, showarrow: false, xanchor: "right", yanchor: e[0] > "2026-10" ? "bottom" : "top", font: { size: 11, color: C.gris } })) })];
}

function forward() {
  const l = D.courbe_forward, m = petit();
  const reperes = [[212.71, "Prix de gros moyen, novembre 2026 : 213 €"], [61.1, "Moyenne 2025 : 61 €"]];
  return [[{ type: "bar", x: l.map(r => (m ? r.contrat.replace("Année ", "") : r.contrat).replace(" (", "<br>(")), y: l.map(r => +r.prix), marker: { color: l.map((_, i) => i ? C.bleu : C.gaz) }, width: 0.62,
    text: l.map(r => nb(+r.prix, 0) + " €"), textposition: "inside", insidetextanchor: "end", insidetextfont: { color: l.map((_, i) => i ? "#fff" : C.encre), size: m ? 13 : 16 }, hovertemplate: "%{x} : %{y:.2f} €/MWh<extra></extra>" }],
    mise({ margin: { l: 40, r: 8, t: 12, b: 48 }, xaxis: { type: "category", tickfont: { size: m ? 11 : 13, color: C.encre }, tickangle: 0 }, yaxis: { range: [0, 240] },
      shapes: reperes.map(r => ({ type: "line", xref: "paper", x0: 0, x1: 1, y0: r[0], y1: r[0], line: { color: C.gris, width: 1, dash: "dash" } })),
      annotations: [{ xref: "paper", x: 1, y: 212.71, text: reperes[0][1], showarrow: false, xanchor: "right", yanchor: "bottom" },
        { xref: "paper", x: 1, y: 118, text: m ? "" : "Ligne basse : moyenne 2025, 61 €", showarrow: false, xanchor: "right", yanchor: "bottom" }] })];
}

function gnlUs() {
  const mois = ["Octobre 2026", "Novembre 2026"];
  return [mois.map((m, i) => { const l = D.gnl_us_destinations.filter(r => r.mois === m);
    return { type: "bar", name: m, x: l.map(r => r.region), y: l.map(r => +r.mt), marker: { color: i ? C.gaz : C.brume }, text: l.map(r => nb(+r.mt, 2)),
      textposition: "outside", cliponaxis: false, textfont: { color: C.encre, size: 14 }, hovertemplate: "%{x} : %{y:.2f} Mt<extra>" + m + "</extra>" }; }),
    mise({ barmode: "group", bargap: 0.4, margin: { l: 36, r: 8, t: 28, b: 30 }, legend: { orientation: "h", x: 0, y: -0.12, font: { color: C.encre } }, xaxis: { tickfont: { size: 14, color: C.encre } } })];
}

const DESSINS = { flux, parts: comparaison, mix: comparaison, prix, forward, "gnl-us": gnlUs };

for (const el of document.querySelectorAll("[data-graphique]")) {
  const options = { responsive: true, displayModeBar: false };
  if (!window.Plotly) { el.textContent = "Graphique indisponible : la bibliothèque Plotly n'a pas pu être chargée."; el.style.height = "auto"; continue; }
  const dessiner = vue => Plotly.react(el, ...DESSINS[el.dataset.graphique](vue), options);
  dessiner(0);
  const boutons = el.closest("figure").querySelectorAll(".bascule button");
  for (const b of boutons) b.addEventListener("click", () => {
    for (const x of boutons) x.setAttribute("aria-pressed", x === b);
    dessiner(+b.dataset.vue);
  });
}
