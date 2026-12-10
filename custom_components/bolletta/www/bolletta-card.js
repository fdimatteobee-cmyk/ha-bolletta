import legacyElectricityCard from "./legacy-electricity-config.js";

const DOMAIN = "bolletta";
const CARD_TYPE = "custom:bolletta-electricity-card";
const PERIOD_ENTITY = "input_select.bolletta_periodo_visualizzato";
const PERIOD_SENSOR = "sensor.bolletta_vista_periodo";
const CHART_SENSOR = "sensor.bollette_grafico_12_mesi";

const METRIC_ENTITIES = {
  bill_total: "sensor.bolletta_vista_totale_bolletta",
  consumption: "sensor.bolletta_vista_totale_consumi_bimestre",
  consumption_cost: "sensor.bolletta_vista_subtotale_quota_consumi",
  supply_cost: "sensor.bolletta_vista_quota_vendita_energia",
  network_cost: "sensor.bolletta_vista_quota_spesa_rete_e_oneri",
  fixed_costs: "sensor.bolletta_vista_totale_costi_fissi",
  fixed_fee: "sensor.bolletta_vista_quota_fissa_bimestrale",
  power_fee: "sensor.bolletta_vista_quota_potenza_6kw_bimestrale",
  taxable_amount: "sensor.bolletta_vista_imponibile_iva",
  taxes_total: "sensor.bolletta_vista_totale_imposte_e_accise",
  vat: "sensor.bolletta_vista_iva",
  excise: "sensor.bolletta_vista_accise",
  rai_fee: "sensor.bolletta_vista_canone_rai",
};

const MONTH_LABELS = [
  "GENNAIO-FEBBRAIO",
  "MARZO-APRILE",
  "MAGGIO-GIUGNO",
  "LUGLIO-AGOSTO",
  "SETTEMBRE-OTTOBRE",
  "NOVEMBRE-DICEMBRE",
];
const SHORT_LABELS = ["GEN-FEB", "MAR-APR", "MAG-GIU", "LUG-AGO", "SET-OTT", "NOV-DIC"];

function periodOrdinal(key) {
  const match = /^(\d{4})-(\d{2})$/.exec(key || "");
  if (!match) return null;
  const year = Number(match[1]);
  const month = Number(match[2]);
  if (month < 1 || month > 11 || month % 2 !== 1) return null;
  return year * 6 + (month - 1) / 2;
}

function periodFromOrdinal(ordinal) {
  const year = Math.floor(ordinal / 6);
  const slot = ordinal - year * 6;
  const startMonth = slot * 2 + 1;
  return {
    key: `${year}-${String(startMonth).padStart(2, "0")}`,
    label: `${MONTH_LABELS[slot]} ${year}`,
    short: `${SHORT_LABELS[slot]} ${year}`,
  };
}

function labelForPeriod(key, suppliedLabel) {
  if (suppliedLabel) return suppliedLabel;
  const ordinal = periodOrdinal(key);
  return ordinal === null ? key : periodFromOrdinal(ordinal).label;
}

function shortPeriodLabel(label) {
  for (let i = 0; i < MONTH_LABELS.length; i += 1) {
    if (label.startsWith(MONTH_LABELS[i])) {
      return label.replace(MONTH_LABELS[i], SHORT_LABELS[i]);
    }
  }
  return label;
}

function finiteNumber(value) {
  if (typeof value === "number") return Number.isFinite(value) ? value : null;
  if (typeof value === "string" && value.trim() !== "") {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

function makeState(entityId, state, attributes = {}) {
  const timestamp = new Date().toISOString();
  return {
    entity_id: entityId,
    state: String(state),
    attributes,
    last_changed: timestamp,
    last_updated: timestamp,
    context: {},
  };
}

class BollettaElectricityCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = { type: CARD_TYPE, initial_period: "current" };
    this._hass = null;
    this._card = null;
    this._selectedKey = null;
    this._history = null;
    this._loading = false;
    this._refreshPromise = null;
    this._creating = false;
    this._lastRefreshAt = 0;
    this._renderShell();
  }

  static getConfigElement() {
    return document.createElement("bolletta-electricity-card-editor");
  }

  static getStubConfig() {
    return { type: CARD_TYPE, initial_period: "current" };
  }

  setConfig(config) {
    if (!config || typeof config !== "object") {
      throw new Error("Configurazione della card Bolletta non valida.");
    }
    this._config = { ...config, type: CARD_TYPE };
    if (!["current", "latest"].includes(this._config.initial_period)) {
      this._config.initial_period = "current";
    }
    this._selectedKey = null;
    if (this._hass) void this._refresh();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._hass && !this._card && !this._creating) {
      void this._createChildCard();
    } else if (this._hass && this._card && Date.now() - this._lastRefreshAt >= 30000) {
      void this._refresh();
    }
  }

  get hass() {
    return this._hass;
  }

  getCardSize() {
    return 8;
  }

  _renderShell() {
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; }
        #mount { display: block; }
        #status {
          padding: 18px;
          border-radius: 16px;
          background: var(--ha-card-background, var(--card-background-color, white));
          color: var(--primary-text-color);
          border: 1px solid var(--divider-color);
          font-size: 14px;
          line-height: 1.5;
        }
        #status[hidden] { display: none; }
      </style>
      <div id="status" role="status">Caricamento bolletta…</div>
      <div id="mount" hidden></div>
    `;
    this._status = this.shadowRoot.getElementById("status");
    this._mount = this.shadowRoot.getElementById("mount");
  }

  async _createChildCard() {
    if (this._creating) return;
    this._creating = true;
    try {
      if (typeof window.loadCardHelpers !== "function") {
        throw new Error("Home Assistant non espone loadCardHelpers().");
      }
      const helpers = await window.loadCardHelpers();
      this._card = helpers.createCardElement(structuredClone(legacyElectricityCard));
      this._mount.replaceChildren(this._card);
      await this._refresh();
    } catch (error) {
      this._showStatus(error?.message || String(error));
    } finally {
      this._creating = false;
    }
  }

  async _callHistory(periodKey) {
    const serviceData = { supply: "electricity", limit: 120 };
    if (periodKey) serviceData.period_key = periodKey;
    const result = await this._hass.callService(
      DOMAIN, "get_history", serviceData, undefined, false, true
    );
    const response = result?.response ?? result;
    if (!response || !response.current_period || !Array.isArray(response.records)) {
      throw new Error("Il servizio bolletta.get_history non ha restituito una risposta valida.");
    }
    return response;
  }

  async _refresh() {
    if (!this._hass || !this._card || this._loading) return this._refreshPromise;
    this._loading = true;
    this._refreshPromise = (async () => {
      try {
        this._lastRefreshAt = Date.now();
        const data = await this._callHistory(this._selectedKey);
        const currentKey = data.current_period.period_key;
        if (!this._selectedKey) {
          this._selectedKey = this._config.initial_period === "latest"
            ? (data.selected?.period_key || currentKey)
            : currentKey;
        }
        this._history = data;
        const record = data.records.find((item) => item.period_key === this._selectedKey);
        const isCurrent = this._selectedKey === currentKey;
        const values = isCurrent ? data.current_values : record?.values;
        const total = finiteNumber(values?.bill_total);
        if (!values || total === null) {
          const message = isCurrent
            ? "La stima corrente non è ancora disponibile. Controlla la configurazione degli input della fornitura elettrica."
            : "Non esiste uno snapshot per il bimestre selezionato.";
          if (!isCurrent && this._card) {
            // Keep the original card visible so its previous/next controls remain usable.
            this._card.hass = this._createHassProxy();
            this._showStatus(message, true);
          } else {
            this._showStatus(message);
          }
          return;
        }
        this._status.hidden = true;
        this._mount.hidden = false;
        this._card.hass = this._createHassProxy();
      } catch (error) {
        this._showStatus(error?.message || String(error));
      } finally {
        this._loading = false;
      }
    })();
    return this._refreshPromise;
  }

  _showStatus(message, keepCard = false) {
    this._mount.hidden = !keepCard;
    this._status.hidden = false;
    this._status.textContent = message;
  }

  _periodOptions() {
    const data = this._history;
    if (!data) return [];
    const byKey = new Map();
    const currentOrdinal = periodOrdinal(data.current_period.period_key);
    const recordOrdinals = data.records
      .map((item) => periodOrdinal(item.period_key))
      .filter((ordinal) => ordinal !== null);
    const earliestOrdinal = recordOrdinals.length
      ? Math.min(...recordOrdinals, currentOrdinal)
      : currentOrdinal;

    // Include empty calendar bimesters too: navigation must not skip a period
    // merely because no snapshot was saved for it.
    for (let ordinal = earliestOrdinal; ordinal <= currentOrdinal; ordinal += 1) {
      const period = periodFromOrdinal(ordinal);
      byKey.set(period.key, { key: period.key, label: period.label });
    }
    for (const item of data.records) {
      byKey.set(item.period_key, {
        key: item.period_key,
        label: labelForPeriod(item.period_key, item.period_label),
      });
    }
    byKey.set(data.current_period.period_key, {
      key: data.current_period.period_key,
      label: data.current_period.period_label,
    });
    return [...byKey.values()].sort((a, b) => periodOrdinal(b.key) - periodOrdinal(a.key));
  }

  _selectRelative(direction) {
    const options = this._periodOptions();
    const index = options.findIndex((item) => item.key === this._selectedKey);
    if (index < 0) return Promise.resolve();
    const nextIndex = Math.max(0, Math.min(options.length - 1, index + direction));
    if (nextIndex === index) return Promise.resolve();
    this._selectedKey = options[nextIndex].key;
    return this._refresh();
  }

  _selectLabel(label) {
    const option = this._periodOptions().find((item) => item.label === label);
    if (!option || option.key === this._selectedKey) return Promise.resolve();
    this._selectedKey = option.key;
    return this._refresh();
  }

  _syntheticStates() {
    const data = this._history;
    const options = this._periodOptions();
    const selected = options.find((item) => item.key === this._selectedKey);
    const selectedLabel = selected?.label || data.current_period.period_label;
    const isCurrent = this._selectedKey === data.current_period.period_key;
    const record = data.records.find((item) => item.period_key === this._selectedKey);
    const values = isCurrent ? (data.current_values || {}) : (record?.values || {});
    const synthetic = {};

    for (const [metric, entityId] of Object.entries(METRIC_ENTITIES)) {
      const value = values[metric];
      synthetic[entityId] = makeState(entityId, value === null || value === undefined ? "0" : value, {
        metric,
        supply: "electricity",
      });
    }

    synthetic[PERIOD_ENTITY] = makeState(PERIOD_ENTITY, selectedLabel, {
      options: options.map((item) => item.label),
      editable: false,
    });
    synthetic[PERIOD_SENSOR] = makeState(PERIOD_SENSOR, selectedLabel, {
      period_key: this._selectedKey,
      is_current: isCurrent,
    });

    const currentOrdinal = periodOrdinal(data.current_period.period_key);
    const chartPeriods = Array.from({ length: 6 }, (_, index) =>
      periodFromOrdinal(currentOrdinal - 5 + index)
    );
    const recordsByKey = new Map(data.records.map((item) => [item.period_key, item]));
    const chartValues = chartPeriods.map((period) => {
      if (period.key === data.current_period.period_key) {
        return finiteNumber(data.current_values?.bill_total);
      }
      return finiteNumber(recordsByKey.get(period.key)?.values?.bill_total);
    });
    const chartLabels = chartPeriods.map((period) => period.short);
    synthetic[CHART_SENSOR] = makeState(CHART_SENSOR, "ready", {
      labels: chartLabels.join("|"),
      totale_bolletta: chartValues.map((value) => value === null ? "null" : String(value)).join("|"),
    });

    return synthetic;
  }

  _createHassProxy() {
    const host = this._hass;
    const wrapper = this;
    const synthetic = this._syntheticStates();
    return new Proxy(host, {
      get(target, property) {
        if (property === "states") return { ...target.states, ...synthetic };
        if (property === "callService") {
          return (domain, service, serviceData, targetSelector, notifyOnError, returnResponse) => {
            if (domain === "input_select" && service === "select_next") {
              return wrapper._selectRelative(1);
            }
            if (domain === "input_select" && service === "select_previous") {
              return wrapper._selectRelative(-1);
            }
            if (domain === "input_select" && service === "select_option") {
              return wrapper._selectLabel(serviceData?.option);
            }
            return target.callService(
              domain, service, serviceData, targetSelector, notifyOnError, returnResponse
            );
          };
        }
        const value = Reflect.get(target, property, target);
        return typeof value === "function" ? value.bind(target) : value;
      },
    });
  }
}

class BollettaElectricityCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = { type: CARD_TYPE, initial_period: "current" };
  }

  setConfig(config) {
    this._config = { ...this._config, ...config };
    this._render();
  }

  connectedCallback() {
    this._render();
  }

  _render() {
    if (!this.shadowRoot) return;
    const selected = this._config.initial_period === "latest" ? "latest" : "current";
    this.shadowRoot.innerHTML = `
      <style>
        .field { display: flex; flex-direction: column; gap: 8px; padding: 12px 0; }
        label { color: var(--primary-text-color); font-weight: 500; }
        select {
          box-sizing: border-box; width: 100%; min-height: 40px; padding: 8px 10px;
          color: var(--primary-text-color); background: var(--card-background-color);
          border: 1px solid var(--divider-color); border-radius: 8px; font: inherit;
        }
        p { color: var(--secondary-text-color); font-size: 13px; line-height: 1.45; margin: 4px 0 0; }
      </style>
      <div class="field">
        <label for="initial-period">Periodo mostrato all'apertura</label>
        <select id="initial-period">
          <option value="current" ${selected === "current" ? "selected" : ""}>Bimestre in corso</option>
          <option value="latest" ${selected === "latest" ? "selected" : ""}>Ultima bolletta salvata</option>
        </select>
        <p>La navigazione della card permette comunque di consultare tutti i bimestri disponibili.</p>
      </div>
    `;
    this.shadowRoot.getElementById("initial-period")?.addEventListener("change", (event) => {
      this._config = { ...this._config, initial_period: event.target.value };
      this.dispatchEvent(new CustomEvent("config-changed", {
        detail: { config: this._config },
        bubbles: true,
        composed: true,
      }));
    });
  }
}

if (!customElements.get("bolletta-electricity-card")) {
  customElements.define("bolletta-electricity-card", BollettaElectricityCard);
}
if (!customElements.get("bolletta-electricity-card-editor")) {
  customElements.define("bolletta-electricity-card-editor", BollettaElectricityCardEditor);
}
window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === CARD_TYPE)) {
  window.customCards.push({
    type: CARD_TYPE,
    name: "HA Bolletta — Energia elettrica",
    description: "Card elettrica basata sul layout originale, con storico integrato.",
    preview: false,
  });
}
