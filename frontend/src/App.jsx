import { useState } from "react";
import { jsPDF } from "jspdf";
import autoTable from "jspdf-autotable";
import "./App.css";


const API_URL = import.meta.env.DEV
  ? "http://127.0.0.1:8000"
  : "";


function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [latitude, setLatitude] = useState("35.1856");
  const [longitude, setLongitude] = useState("33.3823");
  const [consumption, setConsumption] = useState("500");
  const [price, setPrice] = useState("0.25");
  const [locating, setLocating] = useState(false);
  const [locationStatus, setLocationStatus] = useState("");

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleUseLocation() {
    if (!navigator.geolocation) {
      setLocationStatus("Geolocation is not supported by your browser.");
      return;
    }

    setLocating(true);
    setLocationStatus("");

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLatitude(String(position.coords.latitude));
        setLongitude(String(position.coords.longitude));
        setLocationStatus("Location detected successfully.");
        setLocating(false);
      },
      (err) => {
        const messages = {
          1: "Location permission denied. Allow location access in your browser settings.",
          2: "Your location could not be determined. Check your device location settings.",
          3: "Location request timed out. Please try again.",
        };

        setLocationStatus(messages[err.code] || "Unable to detect your location.");
        setLocating(false);
      },
      {
        enableHighAccuracy: false,
        timeout: 15000,
        maximumAge: 60000,
      }
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResults(null);

    try {
      const response = await fetch(`${API_URL}/estimate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          latitude: Number(latitude),
          longitude: Number(longitude),
          monthly_consumption: Number(consumption),
          electricity_price: Number(price),
          installation_cost_per_kw: 1400,
          panel_power_w: 400,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Could not calculate your solar estimate."
        );
      }

      setResults(data);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to the backend. Make sure FastAPI is running on port 8000."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  function handleDownloadReport() {
    if (!results) return;

    const doc = new jsPDF();
    const today = new Date().toLocaleDateString();

    const number = (value) =>
      value == null ? "N/A" : Number(value).toLocaleString(undefined, {
        maximumFractionDigits: 2,
      });

    const money = (value) =>
      value == null ? "N/A" : `EUR ${Number(value).toLocaleString(undefined, {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`;

    // Report heading
    doc.setFont("helvetica", "bold");
    doc.setFontSize(22);
    doc.setTextColor(25, 77, 54);
    doc.text("SolarWise", 14, 20);

    doc.setFontSize(15);
    doc.setTextColor(32, 51, 42);
    doc.text("Solar Energy Assessment Report", 14, 31);

    doc.setFont("helvetica", "normal");
    doc.setFontSize(10);
    doc.setTextColor(100, 110, 103);
    doc.text(`Generated: ${today}`, 14, 39);

    // Property information
    autoTable(doc, {
      startY: 48,
      head: [["Property Details", "Value"]],
      body: [
        ["Latitude", latitude],
        ["Longitude", longitude],
        ["Monthly electricity consumption", `${consumption} kWh`],
        ["Electricity price", `EUR ${price}/kWh`],
      ],
      theme: "grid",
      headStyles: { fillColor: [39, 103, 73] },
    });

    // Solar system and energy results
    autoTable(doc, {
      startY: doc.lastAutoTable.finalY + 10,
      head: [["Solar System & Energy Analysis", "Estimated Result"]],
      body: [
        ["Annual consumption", `${number(results.annual_consumption_kwh)} kWh`],
        ["Annual solar generation", `${number(results.estimated_annual_generation_kwh)} kWh`],
        ["Annual PV yield per kW", `${number(results.annual_pv_yield_per_kw_kwh)} kWh/kW`],
        ["Calculated capacity", `${number(results.calculated_capacity_kw)} kW`],
        ["Installed capacity", `${number(results.installed_capacity_kw)} kW`],
        ["Number of solar panels", number(results.number_of_panels)],
        ["Panel power", "400 W"],
        ["Self-consumed energy", `${number(results.estimated_self_consumed_kwh)} kWh`],
        ["Exported energy", `${number(results.estimated_exported_kwh)} kWh`],
        ["Grid electricity required", `${number(results.estimated_grid_import_kwh)} kWh`],
      ],
      theme: "grid",
      headStyles: { fillColor: [39, 103, 73] },
    });

    // Financial analysis
    autoTable(doc, {
      startY: doc.lastAutoTable.finalY + 10,
      head: [["Financial Analysis", "Estimated Result"]],
      body: [
        ["Installation cost", money(results.estimated_installation_cost)],
        ["Annual bill savings", money(results.estimated_bill_savings)],
        ["Export income", money(results.estimated_export_income)],
        ["Gross annual benefit", money(results.estimated_gross_annual_benefit)],
        ["Annual maintenance", money(results.estimated_annual_maintenance)],
        ["Net annual benefit", money(results.estimated_net_annual_benefit)],
        ["Estimated annual savings", money(results.estimated_annual_savings)],
        ["Payback period", results.estimated_payback_years == null
          ? "N/A"
          : `${number(results.estimated_payback_years)} years`],
        ["20-year net savings", money(results.estimated_20_year_net_savings)],
      ],
      theme: "grid",
      headStyles: { fillColor: [39, 103, 73] },
    });

    // Assumptions and disclaimer
    autoTable(doc, {
      startY: doc.lastAutoTable.finalY + 10,
      head: [["Model Assumptions"]],
      body: [
        ["Installation cost: EUR 1,400 per kW"],
        ["Panel power: 400 W"],
        ["Self-consumption ratio: 40%"],
        ["Export compensation: EUR 0.08 per kWh"],
        ["Annual maintenance: EUR 100"],
        ["Annual panel degradation: 0.5%"],
      ],
      theme: "grid",
      headStyles: { fillColor: [39, 103, 73] },
    });

    const finalY = doc.lastAutoTable.finalY + 10;

    doc.setFontSize(9);
    doc.setTextColor(100, 100, 100);
    const disclaimer =
      "Disclaimer: This report provides preliminary estimates, not a guaranteed quote or engineering assessment. Actual results depend on roof conditions, shading, installation costs, electricity tariffs, maintenance, and local regulations.";

    const lines = doc.splitTextToSize(disclaimer, 180);

    if (finalY + lines.length * 5 > 280) {
      doc.addPage();
      doc.text(lines, 14, 20);
    } else {
      doc.text(lines, 14, finalY);
    }

    // Page numbers
    const pageCount = doc.internal.getNumberOfPages();

    for (let i = 1; i <= pageCount; i++) {
      doc.setPage(i);
      doc.setFontSize(8);
      doc.setTextColor(130, 130, 130);
      doc.text(
        `SolarWise | Page ${i} of ${pageCount}`,
        14,
        290
      );
    }

    doc.save(`SolarWise_Report_${new Date().toISOString().slice(0, 10)}.pdf`);
  }

  const formatNumber = (value) =>
    value == null
      ? "N/A"
      : Number(value).toLocaleString(undefined, {
          maximumFractionDigits: 2,
        });

  const formatMoney = (value) =>
    value == null
      ? "N/A"
      : `€${Number(value).toLocaleString(undefined, {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        })}`;

  return (
    <div className={`app ${darkMode ? "dark-mode" : ""}`}>
      <header className="navbar">
        <div className="brand">
          <span className="brand-icon">☀</span>
          <span>
            Solar<span className="accent">Wise</span>
          </span>
        </div>
        <div className="nav-actions">
  <span className="status">Solar Energy Estimator</span>

  <button
    type="button"
    className="theme-toggle"
    onClick={() => setDarkMode(!darkMode)}
    aria-label={darkMode ? "Switch to light mode" : "Switch to dark mode"}
  >
    {darkMode ? "Light mode" : "Dark mode"}
  </button>
</div>
      </header>

      <main className="container">
        <section className="hero">
          <span className="eyebrow">CLEAN ENERGY • SMARTER SAVINGS</span>
          <h1>
            Power your future
            <br />
            with <span className="accent">solar energy.</span>
          </h1>
          <p>
            Discover your solar potential, estimate your savings, and find the
            right system for your home.
          </p>
        </section>

        <div className="dashboard-layout">
          {/* LEFT COLUMN: INPUT FORM */}
          <section className="form-card">
            <div className="section-heading">
              <div>
                <h2>Your property details</h2>
                <p>Enter your location and electricity usage to get started.</p>
              </div>
              <span className="step">STEP 01</span>
            </div>

            <form onSubmit={handleSubmit}>
              <button
                type="button"
                className="location-button"
                onClick={handleUseLocation}
                disabled={locating}
              >
                <span>⌖</span>
                {locating ? "Detecting your location..." : "Use my location"}
              </button>

              {locationStatus && (
                <p className="location-status" role="status">
                  {locationStatus}
                </p>
              )}

              <div className="form-grid">
                <label>
                  Latitude
                  <input
                    type="number"
                    step="any"
                    min="-90"
                    max="90"
                    value={latitude}
                    onChange={(e) => setLatitude(e.target.value)}
                    required
                  />
                </label>

                <label>
                  Longitude
                  <input
                    type="number"
                    step="any"
                    min="-180"
                    max="180"
                    value={longitude}
                    onChange={(e) => setLongitude(e.target.value)}
                    required
                  />
                </label>

                <label>
                  Monthly electricity consumption (kWh)
                  <input
                    type="number"
                    min="1"
                    step="any"
                    value={consumption}
                    onChange={(e) => setConsumption(e.target.value)}
                    required
                  />
                </label>

                <label>
                  Electricity price (€/kWh)
                  <input
                    type="number"
                    min="0.01"
                    step="any"
                    value={price}
                    onChange={(e) => setPrice(e.target.value)}
                    required
                  />
                </label>
              </div>

              <button
                type="submit"
                className="estimate-button"
                disabled={loading}
              >
                {loading ? "Calculating..." : "Calculate my solar potential"}
                <span>{loading ? "⏳" : "→"}</span>
              </button>
            </form>

            <p className="note">
              Estimates use solar production data from PVGIS.
            </p>
          </section>

          {/* RIGHT COLUMN: RESULTS AND ERRORS */}
          <div className="dashboard-results">
            {error && (
              <div className="message error" role="alert">
                <strong>Something went wrong</strong>
                <p>{error}</p>
              </div>
            )}

            {!results && !error && !loading && (
              <section className="empty-results">
                <div className="empty-icon">☀</div>
                <h2>Your solar potential</h2>
                <p>
                  Enter your property details and calculate your estimate. Your
                  solar production, savings, and payback period will appear
                  here.
                </p>
                <div className="empty-divider" />
                <div className="empty-feature">
                  <span>01</span>
                  <div>
                    <strong>Solar production</strong>
                    <p>Estimate your system's annual energy generation.</p>
                  </div>
                </div>
                <div className="empty-feature">
                  <span>02</span>
                  <div>
                    <strong>Financial savings</strong>
                    <p>Explore potential savings and installation costs.</p>
                  </div>
                </div>
              </section>
            )}

            {loading && (
              <section className="empty-results">
                <h2>Calculating your estimate...</h2>
                <p>Retrieving solar production data from PVGIS.</p>
              </section>
            )}

            {results && (
              <section className="results">
                <div className="section-heading">
                  <div>
                    <span className="eyebrow">YOUR ESTIMATE</span>
                    <h2>Solar results</h2>
                    <p>Based on your inputs and PVGIS data.</p>
                  </div>
                </div>

                <div className="results-grid">
                  <article className="result-card featured">
                    <span>Estimated annual savings</span>
                    <strong>{formatMoney(results.estimated_annual_savings)}</strong>
                    <small>Per year</small>
                  </article>

                  <article className="result-card">
                    <span>Installed capacity</span>
                    <strong>{formatNumber(results.installed_capacity_kw)} kW</strong>
                    <small>
                      Calculated: {formatNumber(results.calculated_capacity_kw)} kW
                    </small>
                  </article>

                  <article className="result-card">
                    <span>Solar panels</span>
                    <strong>{formatNumber(results.number_of_panels)}</strong>
                    <small>400 W per panel</small>
                  </article>

                  <article className="result-card">
                    <span>Annual generation</span>
                    <strong>
                      {formatNumber(results.estimated_annual_generation_kwh)} kWh
                    </strong>
                    <small>Estimated yearly production</small>
                  </article>

                  <article className="result-card">
                    <span>Installation cost</span>
                    <strong>{formatMoney(results.estimated_installation_cost)}</strong>
                    <small>Estimated upfront cost</small>
                  </article>

                  <article className="result-card">
                    <span>Payback period</span>
                    <strong>
                      {results.estimated_payback_years == null
                        ? "N/A"
                        : `${formatNumber(results.estimated_payback_years)} years`}
                    </strong>
                    <small>Estimated cost recovery</small>
                  </article>

                  <article className="result-card">
                    <span>20-year net savings</span>
                    <strong>
                      {formatMoney(results.estimated_20_year_net_savings)}
                    </strong>
                    <small>After installation cost</small>
                  </article>

                  <article className="result-card">
                    <span>Annual consumption</span>
                    <strong>
                      {formatNumber(results.annual_consumption_kwh)} kWh
                    </strong>
                    <small>Based on monthly usage</small>
                  </article>

                  <article className="result-card">
                    <span>Annual bill savings</span>
                    <strong>{formatMoney(results.estimated_bill_savings)}</strong>
                    <small>From solar energy you use</small>
                  </article>

                  <article className="result-card">
                    <span>Export income</span>
                    <strong>{formatMoney(results.estimated_export_income)}</strong>
                    <small>Estimated income from surplus energy</small>
                  </article>

                  <article className="result-card">
                    <span>Annual maintenance</span>
                    <strong>
                      {formatMoney(results.estimated_annual_maintenance)}
                    </strong>
                    <small>Estimated yearly maintenance cost</small>
                  </article>

                  <article className="result-card">
                    <span>Net annual benefit</span>
                    <strong>
                      {formatMoney(results.estimated_net_annual_benefit)}
                    </strong>
                    <small>After annual maintenance</small>
                  </article>

                  <article className="result-card">
                    <span>Solar energy used directly</span>
                    <strong>
                      {formatNumber(results.estimated_self_consumed_kwh)} kWh
                    </strong>
                    <small>Estimated annual self-consumption</small>
                  </article>

                  <article className="result-card">
                    <span>Energy exported</span>
                    <strong>
                      {formatNumber(results.estimated_exported_kwh)} kWh
                    </strong>
                    <small>Estimated annual surplus</small>
                  </article>

                  <article className="result-card">
                    <span>Grid electricity required</span>
                    <strong>
                      {formatNumber(results.estimated_grid_import_kwh)} kWh
                    </strong>
                    <small>Estimated annual grid imports</small>
                  </article>
                </div>
                    <button
                      type="button"
                      className="report-button"
                      onClick={handleDownloadReport}
                    >
                      Download PDF Report
                      <span>↓</span>
                    </button>
                <p className="disclaimer">
                  These are preliminary estimates, not a guaranteed quote. Actual
                  savings depend on self-consumption, export tariffs,
                  installation conditions, and system maintenance.
                </p>
              </section>
            )}
          </div>
        </div>

        <footer>
          <span>SolarWise</span>
          <span>Building a brighter, more sustainable future.</span>
        </footer>
      </main>
    </div>
  );
}

export default App;