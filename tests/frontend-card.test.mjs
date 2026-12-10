import assert from "node:assert/strict";

class ElementStub {
  constructor() {
    this.shadowRoot = null;
  }
  attachShadow() {
    const nodes = new Map();
    this.shadowRoot = {
      _html: "",
      set innerHTML(value) { this._html = value; },
      get innerHTML() { return this._html; },
      getElementById(id) {
        if (!nodes.has(id)) {
          nodes.set(id, {
            hidden: false,
            textContent: "",
            replaceChildren(...children) { this.children = children; },
            listeners: {},
            addEventListener(name, callback) { this.listeners[name] = callback; },
          });
        }
        return nodes.get(id);
      },
    };
    return this.shadowRoot;
  }
  dispatchEvent(event) { this.lastEvent = event; return true; }
}

const registry = new Map();
globalThis.HTMLElement = ElementStub;
globalThis.CustomEvent = class {
  constructor(type, options) { this.type = type; Object.assign(this, options); }
};
globalThis.customElements = {
  get: (name) => registry.get(name),
  define: (name, klass) => registry.set(name, klass),
};
globalThis.document = {
  createElement: () => new ElementStub(),
};
let childCard;
globalThis.window = {
  customCards: [],
  loadCardHelpers: async () => ({
    createCardElement(config) {
      assert.equal(config.type, "custom:button-card");
      childCard = {
        config,
        _hass: null,
        set hass(value) { this._hass = value; },
        get hass() { return this._hass; },
      };
      return childCard;
    },
  }),
};

await import("../custom_components/bolletta/www/bolletta-card.js");

const Card = registry.get("bolletta-electricity-card");
assert.ok(Card, "electricity card is registered");
assert.ok(registry.get("bolletta-electricity-card-editor"), "visual editor is registered");

const currentPeriod = {
  period_key: "2026-11",
  period_label: "NOVEMBRE-DICEMBRE 2026",
};
const records = [
  ["2026-09", "SETTEMBRE-OTTOBRE 2026", 125],
  ["2026-07", "LUGLIO-AGOSTO 2026", 110],
  ["2026-05", "MAGGIO-GIUGNO 2026", 100],
  ["2026-03", "MARZO-APRILE 2026", 90],
  ["2026-01", "GENNAIO-FEBBRAIO 2026", 80],
].map(([period_key, period_label, bill_total]) => ({
  period_key,
  period_label,
  captured_at: "2026-10-31T23:59:00",
  source: "import",
  values: {
    bill_total,
    consumption: 400,
    consumption_cost: 80,
    supply_cost: 45,
    network_cost: 20,
    fixed_costs: 15,
    fixed_fee: 8,
    power_fee: 7,
    taxable_amount: 120,
    taxes_total: 25,
    vat: 10,
    excise: 15,
    rai_fee: 0,
  },
}));

const historyResponse = {
  supply: "electricity",
  records,
  selected: records[0],
  chart: [],
  available_periods: records.map(({ period_key, period_label }) => ({ period_key, period_label })),
  current_period: currentPeriod,
  current_values: {
    bill_total: 175,
    consumption: 420,
    consumption_cost: 85,
    supply_cost: 48,
    network_cost: 21,
    fixed_costs: 16,
    fixed_fee: 9,
    power_fee: 7,
    taxable_amount: 130,
    taxes_total: 26,
    vat: 11,
    excise: 15,
    rai_fee: 0,
  },
  current_errors: {},
};

const calls = [];
const hass = {
  states: {},
  callService: async (domain, service, serviceData, target, notifyOnError, returnResponse) => {
    calls.push({ domain, service, serviceData, returnResponse });
    return { response: historyResponse };
  },
};

const card = new Card();
card.setConfig({ type: "custom:bolletta-electricity-card", initial_period: "current" });
card._hass = hass;
await card._createChildCard();

assert.equal(card._selectedKey, "2026-11", "default opens the live current period");
assert.equal(
  childCard.hass.states["sensor.bolletta_vista_totale_bolletta"].state,
  "175",
  "current period is rendered from live values"
);
assert.deepEqual(
  childCard.hass.states["input_select.bolletta_periodo_visualizzato"].attributes.options.slice(0, 2),
  ["NOVEMBRE-DICEMBRE 2026", "SETTEMBRE-OTTOBRE 2026"],
  "period options are newest first"
);
assert.equal(
  childCard.hass.states["sensor.bollette_grafico_12_mesi"].attributes.labels,
  "GEN-FEB 2026|MAR-APR 2026|MAG-GIU 2026|LUG-AGO 2026|SET-OTT 2026|NOV-DIC 2026",
  "six chart bars are aligned to the current calendar bimesters"
);

await childCard.hass.callService("input_select", "select_next", {
  entity_id: "input_select.bolletta_periodo_visualizzato",
  cycle: false,
});
assert.equal(card._selectedKey, "2026-09", "select_next navigates to the older snapshot");
assert.equal(
  childCard.hass.states["sensor.bolletta_vista_totale_bolletta"].state,
  "125",
  "historical navigation switches the complete card to the selected snapshot"
);

await childCard.hass.callService("input_select", "select_option", {
  entity_id: "input_select.bolletta_periodo_visualizzato",
  option: "LUGLIO-AGOSTO 2026",
});
assert.equal(card._selectedKey, "2026-07", "chart option selects its matching snapshot");
assert.equal(
  childCard.hass.states["sensor.bolletta_vista_totale_bolletta"].state,
  "110",
  "chart selection renders the matching historical total"
);

await childCard.hass.callService("input_select", "select_previous", {
  entity_id: "input_select.bolletta_periodo_visualizzato",
  cycle: false,
});
assert.equal(card._selectedKey, "2026-09", "select_previous navigates back toward the current period");

assert.ok(calls.every((call) => call.domain === "bolletta" && call.service === "get_history" && call.returnResponse));

const latestCard = new Card();
latestCard.setConfig({ type: "custom:bolletta-electricity-card", initial_period: "latest" });
latestCard._hass = hass;
await latestCard._createChildCard();
assert.equal(latestCard._selectedKey, "2026-09", "latest mode opens the newest saved snapshot");

const gapHass = {
  states: {},
  callService: async () => ({
    response: {
      ...historyResponse,
      records: records.filter((item) => item.period_key !== "2026-07"),
    },
  }),
};
const gapCard = new Card();
gapCard.setConfig({ type: "custom:bolletta-electricity-card", initial_period: "current" });
gapCard._hass = gapHass;
await gapCard._createChildCard();
assert.ok(
  gapCard._periodOptions().some((item) => item.key === "2026-07"),
  "calendar periods without snapshots remain navigable"
);
await gapCard._selectLabel("LUGLIO-AGOSTO 2026");
assert.equal(gapCard._selectedKey, "2026-07", "selecting a missing period does not skip it");
assert.equal(
  gapCard._status.textContent,
  "Non esiste uno snapshot per il bimestre selezionato.",
  "missing periods are explicitly reported instead of showing another period's data"
);
assert.equal(gapCard._mount.hidden, false, "the original card remains visible to allow navigation out of a missing period");
await childCard.hass.callService("input_select", "select_previous", {
  entity_id: "input_select.bolletta_periodo_visualizzato",
  cycle: false,
});
assert.equal(gapCard._selectedKey, "2026-09", "navigation can leave a period without a saved snapshot");


const Editor = registry.get("bolletta-electricity-card-editor");
const editor = new Editor();
editor.setConfig({ type: "custom:bolletta-electricity-card", initial_period: "current" });
const periodSelect = editor.shadowRoot.getElementById("initial-period");
assert.ok(periodSelect.listeners.change, "visual editor registers its period selector");
periodSelect.listeners.change({ target: { value: "latest" } });
assert.equal(editor.lastEvent.type, "config-changed", "visual editor emits Home Assistant config-changed");
assert.equal(editor.lastEvent.detail.config.initial_period, "latest", "visual editor persists the selected initial period");
assert.equal(editor.lastEvent.bubbles, true);
assert.equal(editor.lastEvent.composed, true);

const rolloverHass = {
  states: {},
  callService: async () => ({
    response: {
      ...historyResponse,
      current_period: {
        period_key: "2027-01",
        period_label: "GENNAIO-FEBBRAIO 2027",
      },
      current_values: { ...historyResponse.current_values, bill_total: 190 },
    },
  }),
};
const rolloverCard = new Card();
rolloverCard.setConfig({ type: "custom:bolletta-electricity-card", initial_period: "current" });
rolloverCard._hass = rolloverHass;
await rolloverCard._createChildCard();
assert.equal(rolloverCard._selectedKey, "2027-01", "current period selection crosses the calendar year");
assert.equal(
  childCard.hass.states["sensor.bollette_grafico_12_mesi"].attributes.labels.split("|").slice(-3).join("|"),
  "SET-OTT 2026|NOV-DIC 2026|GEN-FEB 2027",
  "six-period chart labels roll over correctly into the new year"
);

process.stdout.write("Frontend card tests passed.\n");
