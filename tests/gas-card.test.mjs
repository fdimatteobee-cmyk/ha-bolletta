import assert from "node:assert/strict";
import legacyGasCard from "../custom_components/bolletta/www/legacy-gas-config.js";

class ElementStub {
  constructor() { this.shadowRoot = null; }
  attachShadow() {
    const nodes = new Map();
    this.shadowRoot = {
      _html: "",
      set innerHTML(value) { this._html = value; },
      get innerHTML() { return this._html; },
      getElementById(id) {
        if (!nodes.has(id)) nodes.set(id, {
          hidden: false, textContent: "", listeners: {},
          replaceChildren(...children) { this.children = children; },
          addEventListener(name, callback) { this.listeners[name] = callback; },
        });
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
globalThis.document = { createElement: () => new ElementStub() };
let childCard;
globalThis.window = {
  customCards: [],
  loadCardHelpers: async () => ({
    createCardElement(config) {
      assert.equal(config.type, "custom:button-card");
      childCard = {
        config, _hass: null,
        set hass(value) { this._hass = value; },
        get hass() { return this._hass; },
      };
      return childCard;
    },
  }),
};

await import("../custom_components/bolletta/www/bolletta-gas-card.js");

const Card = registry.get("bolletta-gas-card");
assert.ok(Card, "gas card is registered");
assert.ok(registry.get("bolletta-gas-card-editor"), "gas visual editor is registered");
assert.ok(window.customCards.some((item) => item.type === "custom:bolletta-gas-card"));

const currentPeriod = { period_key: "2026-11", period_label: "NOVEMBRE-DICEMBRE 2026" };
const records = [
  ["2026-09", "SETTEMBRE-OTTOBRE 2026", 125],
  ["2026-07", "LUGLIO-AGOSTO 2026", 110],
  ["2026-05", "MAGGIO-GIUGNO 2026", 100],
  ["2026-03", "MARZO-APRILE 2026", 90],
  ["2026-01", "GENNAIO-FEBBRAIO 2026", 80],
].map(([period_key, period_label, bill_total]) => ({
  period_key, period_label, captured_at: "2026-10-31T23:59:00", source: "import",
  values: {
    bill_total, consumption: 300, consumption_cost: 75, supply_cost: 45,
    network_cost: 20, fixed_costs: 15, fixed_fee: 9, network_fixed_fee: 6,
    taxable_amount: 120, taxes_total: 25, vat: 10, excise: 15,
  },
}));
const historyResponse = {
  supply: "gas", records, selected: records[0], chart: [],
  available_periods: records.map(({ period_key, period_label }) => ({ period_key, period_label })),
  current_period: currentPeriod,
  current_values: {
    bill_total: 175, consumption: 320, consumption_cost: 85, supply_cost: 50,
    network_cost: 22, fixed_costs: 16, fixed_fee: 10, network_fixed_fee: 6,
    taxable_amount: 130, taxes_total: 26, vat: 11, excise: 15,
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
card.setConfig({ type: "custom:bolletta-gas-card", initial_period: "current" });
card._hass = hass;
await card._createChildCard();
assert.equal(childCard.config.entity, "sensor.bolletta_gas_vista_totale");
assert.deepEqual(childCard.config, legacyGasCard, "the wrapper passes the original gas card configuration through unchanged");
assert.deepEqual(Object.keys(childCard.config.custom_fields), ["header", "hero", "trend", "breakdown"]);
assert.equal(childCard.config.styles.card[0].padding, "20px", "the original gas card spacing is retained");

const referencedSensorIds = new Set();
function collectSensorReferences(value) {
  if (typeof value === "string") {
    for (const match of value.matchAll(/\bsensor\.[a-zA-Z0-9_]+\b/g)) {
      referencedSensorIds.add(match[0]);
    }
  } else if (Array.isArray(value)) {
    value.forEach(collectSensorReferences);
  } else if (value && typeof value === "object") {
    Object.values(value).forEach(collectSensorReferences);
  }
}
collectSensorReferences(legacyGasCard);
for (const entityId of referencedSensorIds) {
  assert.ok(childCard.hass.states[entityId], `original gas card entity ${entityId} has a synthetic binding`);
}
assert.match(childCard.config.styles.card[2].background, /radial-gradient/, "the original gas background is retained");
assert.equal(card._selectedKey, "2026-11");
assert.equal(calls[0].serviceData.supply, "gas");
assert.equal(childCard.hass.states["sensor.bolletta_gas_vista_totale"].state, "175");
assert.equal(childCard.hass.states["sensor.bolletta_gas_vista_consumi"].state, "320");
assert.equal(childCard.hass.states["sensor.bolletta_gas_commercializzazione_fissa"].state, "10");
assert.equal(childCard.hass.states["sensor.bolletta_gas_rete_fissa"].state, "6");
for (const [metric, value] of Object.entries(historyResponse.current_values)) {
  const entityId = {
    bill_total: "sensor.bolletta_gas_vista_totale",
    consumption: "sensor.bolletta_gas_vista_consumi",
    consumption_cost: "sensor.bolletta_gas_vista_subtotale_consumi",
    supply_cost: "sensor.bolletta_gas_vista_vendita",
    network_cost: "sensor.bolletta_gas_vista_rete_oneri",
    fixed_costs: "sensor.bolletta_gas_vista_costi_fissi",
    fixed_fee: "sensor.bolletta_gas_commercializzazione_fissa",
    network_fixed_fee: "sensor.bolletta_gas_rete_fissa",
    taxable_amount: "sensor.bolletta_gas_vista_imponibile",
    taxes_total: "sensor.bolletta_gas_vista_imposte_iva",
    vat: "sensor.bolletta_gas_vista_iva",
    excise: "sensor.bolletta_gas_vista_accise",
  }[metric];
  assert.equal(childCard.hass.states[entityId].state, String(value), `current ${metric} is mapped to its original card entity`);
}

assert.equal(
  childCard.hass.states["sensor.periodo_bolletta_gas_corrente"].state,
  "NOVEMBRE-DICEMBRE 2026",
  "the current-period sensor remains anchored to the live bimestre when browsing history"
);
assert.deepEqual(
  childCard.hass.states["input_select.bolletta_gas_periodo_visualizzato"].attributes.options.slice(0, 2),
  ["NOVEMBRE-DICEMBRE 2026", "SETTEMBRE-OTTOBRE 2026"]
);
assert.equal(
  childCard.hass.states["sensor.bollette_gas_grafico_12_mesi"].attributes.labels,
  "GEN-FEB 2026|MAR-APR 2026|MAG-GIU 2026|LUG-AGO 2026|SET-OTT 2026|NOV-DIC 2026"
);

await childCard.hass.callService("input_select", "select_next", {
  entity_id: "input_select.bolletta_gas_periodo_visualizzato", cycle: false,
});
assert.equal(card._selectedKey, "2026-09");
assert.equal(childCard.hass.states["sensor.bolletta_gas_vista_totale"].state, "125");
assert.equal(childCard.hass.states["sensor.bolletta_gas_commercializzazione_fissa"].state, "9");
assert.equal(childCard.hass.states["sensor.bolletta_gas_rete_fissa"].state, "6");
for (const [metric, value] of Object.entries(records[0].values)) {
  const entityId = {
    bill_total: "sensor.bolletta_gas_vista_totale",
    consumption: "sensor.bolletta_gas_vista_consumi",
    consumption_cost: "sensor.bolletta_gas_vista_subtotale_consumi",
    supply_cost: "sensor.bolletta_gas_vista_vendita",
    network_cost: "sensor.bolletta_gas_vista_rete_oneri",
    fixed_costs: "sensor.bolletta_gas_vista_costi_fissi",
    fixed_fee: "sensor.bolletta_gas_commercializzazione_fissa",
    network_fixed_fee: "sensor.bolletta_gas_rete_fissa",
    taxable_amount: "sensor.bolletta_gas_vista_imponibile",
    taxes_total: "sensor.bolletta_gas_vista_imposte_iva",
    vat: "sensor.bolletta_gas_vista_iva",
    excise: "sensor.bolletta_gas_vista_accise",
  }[metric];
  assert.equal(childCard.hass.states[entityId].state, String(value), `historical ${metric} is mapped to its original card entity`);
}


await childCard.hass.callService("input_select", "select_option", {
  entity_id: "input_select.bolletta_gas_periodo_visualizzato",
  option: "LUGLIO-AGOSTO 2026",
});
assert.equal(card._selectedKey, "2026-07");
assert.equal(childCard.hass.states["sensor.bolletta_gas_vista_totale"].state, "110");

await childCard.hass.callService("input_select", "select_previous", {
  entity_id: "input_select.bolletta_gas_periodo_visualizzato", cycle: false,
});
assert.equal(card._selectedKey, "2026-09");
assert.ok(calls.every((call) => call.domain === "bolletta" && call.service === "get_history" && call.returnResponse));

const latestCard = new Card();
latestCard.setConfig({ type: "custom:bolletta-gas-card", initial_period: "latest" });
latestCard._hass = hass;
await latestCard._createChildCard();
assert.equal(latestCard._selectedKey, "2026-09");

const gapHass = {
  states: {},
  callService: async () => ({ response: {
    ...historyResponse, records: records.filter((item) => item.period_key !== "2026-07"),
  }}),
};
const gapCard = new Card();
gapCard.setConfig({ type: "custom:bolletta-gas-card", initial_period: "current" });
gapCard._hass = gapHass;
await gapCard._createChildCard();
assert.ok(gapCard._periodOptions().some((item) => item.key === "2026-07"));
await gapCard._selectLabel("LUGLIO-AGOSTO 2026");
assert.equal(gapCard._selectedKey, "2026-07");
assert.equal(gapCard._status.textContent, "Non esiste uno snapshot per il bimestre selezionato.");
assert.equal(gapCard._mount.hidden, false);

const Editor = registry.get("bolletta-gas-card-editor");
const editor = new Editor();
editor.setConfig({ type: "custom:bolletta-gas-card", initial_period: "current" });
const periodSelect = editor.shadowRoot.getElementById("initial-period");
assert.ok(periodSelect.listeners.change);
periodSelect.listeners.change({ target: { value: "latest" } });
assert.equal(editor.lastEvent.type, "config-changed");
assert.equal(editor.lastEvent.detail.config.initial_period, "latest");
assert.equal(editor.lastEvent.bubbles, true);
assert.equal(editor.lastEvent.composed, true);

process.stdout.write("Gas frontend card tests passed.\n");
