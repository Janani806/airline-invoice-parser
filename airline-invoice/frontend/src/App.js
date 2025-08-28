import React, { useEffect, useState } from "react";

function App() {
  const [passengers, setPassengers] = useState([]);
  const [invoices, setInvoices] = useState([]);
  const [loading, setLoading] = useState(false);

  // Fetch passenger records
  const fetchPassengers = () => {
    fetch("http://127.0.0.1:8000/api/passengers")
      .then(res => res.json())
      .then(data => setPassengers(data));
  };

  useEffect(() => {
    fetchPassengers();
  }, []);

  // Fetch parsed invoices
  const fetchInvoices = () => {
    fetch("http://127.0.0.1:8000/api/invoices")
      .then(res => res.json())
      .then(data => setInvoices(data))
      .catch(err => console.error(err));
  };

  // Trigger download for a passenger
  const downloadInvoice = async (id) => {
    setLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/download/${id}`, { method: "POST" });
      const data = await res.json();
      console.log(data);
      fetchPassengers(); // refresh passenger status
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  // Trigger parsing for a passenger
  const parseInvoice = async (id) => {
    setLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/parse/${id}`, { method: "POST" });
      const data = await res.json();
      console.log(data);
      fetchPassengers();
      fetchInvoices();
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial, sans-serif" }}>
      <h1>Airline Invoice Dashboard</h1>

      <h2>Passenger Records</h2>
      <table border="1" cellPadding="8" style={{ marginBottom: "20px" }}>
        <thead>
          <tr>
            <th>Name</th>
            <th>Download Status</th>
            <th>Parse Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {passengers.map((p) => (
            <tr key={p.id}>
              <td>{p.name}</td>
              <td>{p.download_status}</td>
              <td>{p.parse_status}</td>
              <td>
                <button
                  onClick={() => downloadInvoice(p.id)}
                  disabled={loading}
                >
                  Download
                </button>
                <button
                  onClick={() => parseInvoice(p.id)}
                  disabled={loading || p.download_status !== "Success"}
                >
                  Parse
                </button>
                {p.download_status === "Success" && (
                  <a
                    href={`http://127.0.0.1:8000/api/pdf/${p.id}`}
                    target="_blank"
                    rel="noreferrer"
                    style={{ marginLeft: "10px" }}
                  >
                    View PDF
                  </a>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2>Parsed Invoices</h2>
      <button onClick={fetchInvoices}>Refresh Invoices</button>
      <table border="1" cellPadding="8" style={{ marginTop: "10px" }}>
        <thead>
          <tr>
            <th>Invoice No</th>
            <th>Date</th>
            <th>Airline</th>
            <th>Amount</th>
            <th>GSTIN</th>
            <th>PDF</th>
          </tr>
        </thead>
        <tbody>
          {invoices.map((inv) => (
            <tr key={inv.id}>
              <td>{inv.invoice_number}</td>
              <td>{inv.date}</td>
              <td>{inv.airline}</td>
              <td>{inv.amount}</td>
              <td>{inv.gstin || "N/A"}</td>
              <td>
                {inv.passenger_id && (
                  <a
                    href={`http://127.0.0.1:8000/api/pdf/${inv.passenger_id}`}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View PDF
                  </a>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {loading && <p>Loading...</p>}
    </div>
  );
}

export default App;
