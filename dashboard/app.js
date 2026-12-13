"use strict";

const data = window.snapshot;
const $ = id => document.getElementById(id);
const pct = x => Number.isFinite(x) ? (100 * x).toFixed(1) + "%" : "—";
const num = x => Number.isFinite(x) ? x.toFixed(2) : "—";
const rupee = x => "₹" + num(x);
const day = x => String(x).slice(0, 10);
const labels = {
  historical_bootstrap: "Historical bootstrap", gbm_historical: "GBM · historical drift",
  gbm_zero: "GBM · zero drift", gbm_benchmark_drift: "GBM · Nifty-informed drift",
  no_change: "No change", historical_mean: "Historical mean",
  historical_empirical: "Empirical horizon returns", block_bootstrap_5d: "Block bootstrap · 5 sessions",
  block_bootstrap_10d: "Block bootstrap · 10 sessions", block_bootstrap_20d: "Block bootstrap · 20 sessions"
};
const palette = ["#087f68", "#9b4b19", "#426ab2", "#805093"];
const modelName = key => labels[key] || key;
const option = (id, values, initial, label = String) => {
  $(id).replaceChildren(...values.map(value => new Option(label(value), value)));
  $(id).value = initial;
};
const metrics = (id, entries) => {
  $(id).replaceChildren(...entries.map(([label, value]) => {
    const box = document.createElement("div");
    box.className = "metric";
    const name = document.createElement("span");
    const amount = document.createElement("strong");
    name.textContent = label;
    amount.textContent = value;
    box.append(name, amount);
    return box;
  }));
};
function table(id, headers, rows, selected = -1) {
  const element = document.createElement("table");
  const header = element.createTHead().insertRow();
  headers.forEach(value => {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.textContent = value;
    header.append(cell);
  });
  const body = element.createTBody();
  rows.forEach((values, index) => {
    const row = body.insertRow();
    if (index === selected) row.className = "selected";
    values.forEach(value => { row.insertCell().textContent = value; });
  });
  $(id).replaceChildren(element);
}

function chart(id, title, values, count, tick, draw, format = num) {
  const valid = values.filter(Number.isFinite);
  if (!valid.length) { $(id).textContent = "No observations"; return; }
  let low = Math.min(...valid);
  let high = Math.max(...valid);
  const pad = Math.max((high - low) * .08, .001);
  low -= pad;
  high += pad;
  const x = i => 75 + i * 685 / Math.max(count - 1, 1);
  const y = v => 232 - (v - low) * 206 / (high - low);
  const grid = Array.from({length: 5}, (_, i) => {
    const v = low + (high - low) * i / 4;
    return `<line x1="75" x2="760" y1="${y(v)}" y2="${y(v)}" stroke="#dbe4df"/><text x="67" y="${y(v)+4}" text-anchor="end">${format(v)}</text>`;
  }).join("");
  const ticks = [...new Set([0, 1, 2, 3, 4].map(i => Math.round((count - 1) * i / 4)))];
  $(id).innerHTML = `<svg viewBox="0 0 790 268" role="img" aria-label="${title}">${grid}${draw(x,y)}${ticks.map(i => `<text x="${x(i)}" y="255" text-anchor="middle">${tick(i)}</text>`).join("")}</svg>`;
}
const points = (values, x, y) => values.flatMap((v,i) => Number.isFinite(v) ? [`${x(i)},${y(v)}`] : []);
const line = (values, x, y, color) => `<polyline points="${points(values,x,y).join(" ")}" fill="none" stroke="${color}" stroke-width="2"/>`;
const band = (lo, hi, x, y, color) => `<polygon points="${points(lo,x,y).concat(points(hi,x,y).reverse()).join(" ")}" fill="${color}"/>`;

function projection() {
  const h = Number($("horizon").value);
  const candidates = data.forecasts.filter(row => row.horizon === h);
  const f = candidates.find(row => row.model === $("model").value);
  const [lo, q25, mid, q75, hi] = f.bands;
  chart("fan", "Monte Carlo percentile fan by trading session", [...lo,...hi], mid.length, String,
    (x,y) => band(lo,hi,x,y,"#cdece3") + band(q25,q75,x,y,"#8fd4c3") + line(mid,x,y,palette[0]));
  metrics("projectStats", [
    ["Median endpoint", rupee(f.median_terminal_price)],
    ["90% endpoint range", `${rupee(lo.at(-1))}–${rupee(hi.at(-1))}`],
    ["Paths ending above close", pct(f.prob_positive)],
    ["Paths with >10% drawdown", pct(f.prob_path_drawdown_gt_10pct)],
    ["Median position P&L", rupee(f.two_share_median_pnl_after_fixed_cost_inr)]
  ]);
  table("forecastTable", ["Model","Mean","Median","Return","P(gain)","P(loss)","95% VaR","95% ES"],
    candidates.map(row => [modelName(row.model), rupee(row.mean_terminal_price),rupee(row.median_terminal_price),
      pct(row.expected_return),pct(row.prob_positive),pct(row.prob_negative),
      pct(row.var_95_terminal_return_loss),pct(row.es_95_terminal_return_loss)]), candidates.indexOf(f));
  $("extraRisk").textContent = [5,10,20].map(k =>
    `Beyond ±${k}%: gain ${pct(f["prob_gain_gt_"+k+"pct"])}, loss ${pct(f["prob_loss_gt_"+k+"pct"])}`
  ).join(" · ") + ` · Median path drawdown ${pct(f.max_drawdown_percentiles[50])}`;
}

function backtest() {
  const h = Number($("testHorizon").value);
  const w = Number($("window").value);
  const model = $("testModel").value;
  const rows = data.scores.filter(r => r.horizon === h && r.window === w).sort((a,b) => a.crps-b.crps);
  const origins = data.origins.filter(r => r.horizon === h && r.window === w && r.model === model);
  chart("testChart","Observed outcome and forecast interval at each target date",
    origins.flatMap(r => [r.interval_low,r.interval_high,r.observed_price]), origins.length,
    i => day(origins[i].target_date).slice(0,7), (x,y) => origins.map((r,i) => {
      const xx = x(i);
      return `<line x1="${xx}" x2="${xx}" y1="${y(r.interval_low)}" y2="${y(r.interval_high)}" stroke="#8fd4c3" stroke-width="5"/>
      <circle cx="${xx}" cy="${y(r.median_forecast)}" r="4" fill="#087f68"/>
      <circle cx="${xx}" cy="${y(r.observed_price)}" r="4.5" fill="#9b4b19"/>`;
    }).join(""));
  table("scores",["Model","Origins","MAE ₹","RMSE ₹","Direction","90% cover","Width ₹","Brier","CRPS ₹"],
    rows.map(r => [modelName(r.model),r.forecasts,num(r.mae), num(r.rmse), pct(r.directional_accuracy),
      pct(r.prediction_interval_90_coverage),num(r.prediction_interval_90_width),num(r.brier_score),num(r.crps)]),
    rows.findIndex(r => r.model === model));
  table("origins",["Forecast origin","Target date","P05 ₹","Median ₹","P95 ₹","Actual ₹","P(gain)"],
    origins.map(r => [day(r.origin),day(r.target_date),num(r.interval_low),num(r.median_forecast),
      num(r.interval_high),num(r.observed_price),pct(r.prob_positive_forecast)]));
}

function history() {
  const mode = $("historyMode").value;
  const series = {
    price: [["price","Adjusted close"],["sma20","20 sessions"],["sma50","50 sessions"],["sma200","200 sessions"]],
    drawdown: [["drawdown","Drawdown from running peak"]],
    vol: [["vol20","20 sessions"],["vol60","60 sessions"],["vol252","252 sessions"]]
  }[mode];
  const values = series.map(([key]) => data.history.map(row => row[key]));
  chart("history", $("historyMode").selectedOptions[0].text, values.flat(), data.history.length,
    i => day(data.history[i].date).slice(0,7),
    (x,y) => values.map((v,i) => line(v,x,y,palette[i])).join(""), mode === "price" ? num : pct);
  $("historyLegend").replaceChildren(...series.map(([,label], i) => {
    const span = document.createElement("span");
    span.style.setProperty("--swatch", palette[i]);
    span.textContent = label;
    return span;
  }));
}

if (!data) {
  $("source").textContent = "No snapshot available. Run the dashboard build command in the README.";
} else {
  const settings = data.settings;
  $("source").textContent = `${data.sessions.toLocaleString()} completed sessions · ${data.start} to ${data.end} · Retrieved ${data.retrieved.slice(0,16).replace("T"," ")} IST · ${data.excluded} partial row(s) excluded`;
  metrics("headline", [["Completed close",rupee(data.spot)],["Annualized return",pct(data.annual_return)],
    ["Annualized volatility",pct(data.volatility)],["Maximum drawdown",pct(data.drawdown)]]);
  const models = [...new Set(data.forecasts.map(r => r.model))];
  option("horizon", settings.horizons, 90);
  option("model", models, "gbm_zero", modelName);
  option("testHorizon", settings.horizons, 90);
  option("window", settings.estimation_windows, 252);
  option("testModel", [...new Set(data.scores.map(r => r.model))], "gbm_zero", modelName);
  ["horizon","model"].forEach(id => $(id).addEventListener("change",projection));
  ["testHorizon","window","testModel"].forEach(id => $(id).addEventListener("change",backtest));
  $("historyMode").addEventListener("change",history);
  $("assumptions").textContent = `${settings.simulation_count.toLocaleString()} simulated paths per model and horizon. Seed ${settings.random_seed}. Full completed history for the projection. Position size ${settings.quantity} shares. Fixed cost ${rupee(settings.transaction_cost_per_share_per_side_inr)} per side per share. VaR and ES describe terminal losses.`;
  $("protocol").textContent = `Estimation windows share forecast dates within each horizon. Outcomes do not overlap within each horizon. ${settings.walk_forward_simulations} paths per Monte Carlo forecast. Lower MAE, RMSE, Brier and CRPS are better. Compare interval coverage with 90% and inspect width and sample size.`;
  metrics("diagnostics", [["Drawdown peak",data.peak],["Drawdown trough",data.trough],
    ["Log-return skew",num(data.skew)],["Excess kurtosis",num(data.kurtosis)],
    ["Lag-one autocorrelation",num(data.autocorrelation)],["Normality test p",data.normality_p.toExponential(2)]]);
  table("references", ["Comparison","Common start","Common end","Paired returns","Adani change","Reference change","Correlation","Beta"],
    data.references.map(r => [r.ticker,r.start,r.end,r.pairs,pct(r.stock_return),pct(r.reference_return),num(r.correlation),num(r.beta)]));
  table("events", ["Date","Volume","Volume z","Large return","Volume spike","Dividend","Split"],
    data.events.map(r => [day(r.Date),r.Volume.toLocaleString(),num(r.volume_zscore),
      r.flag_abnormal_return ? "Yes" : "—",r.flag_volume_spike ? "Yes" : "—",r.Dividends,r["Stock Splits"]]));
  const updateValuation = () => {
    const eps = Number($("eps").value);
    $("pe").textContent = eps > 0 ? num(data.spot / eps) + "× P/E" : "Enter positive EPS";
  };
  $("eps").addEventListener("input", updateValuation);
  projection();
  backtest();
  history();
  updateValuation();
}
