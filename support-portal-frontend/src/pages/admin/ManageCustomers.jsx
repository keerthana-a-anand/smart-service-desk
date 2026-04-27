import { useEffect, useState } from "react";
import AdminLayout from "./AdminLayout";
import api from "../../api/axios";

export default function ManageCustomers() {
  const [customers, setCustomers] = useState([]);

  useEffect(() => {
    loadCustomers();
  }, []);

  const loadCustomers = async () => {
    try {
      const res = await api.get("/users/customers");
      setCustomers(res.data);
    } catch (err) {
      console.error("Failed to load customers", err);
    }
  };

  // ✅ Toggle active/inactive instead of delete
  const toggleStatus = async (id, currentStatus) => {
    const action = currentStatus ? "deactivate" : "activate";
    if (!window.confirm(`Are you sure you want to ${action} this customer?`)) return;
    try {
      await api.patch(`/users/customers/${id}/toggle-status`);
      loadCustomers();
    } catch {
      alert("Status update failed");
    }
  };

  return (
    <AdminLayout>
      <div style={{ padding: 30 }}>
        <h2 style={{ marginBottom: 24, color: "#0b2c5d" }}>
          Manage Customers
        </h2>
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>Name</th>
              <th style={styles.th}>Email</th>
              <th style={styles.th}>Total Tickets</th>
              <th style={styles.th}>Status</th>
              <th style={styles.th}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {customers.length === 0 ? (
              <tr>
                <td colSpan={5} style={styles.empty}>
                  No customers found
                </td>
              </tr>
            ) : (
              customers.map((c) => (
                <tr key={c.id} style={styles.row}>
                  <td style={styles.td}>{c.name}</td>
                  <td style={styles.td}>{c.email}</td>
                  <td style={styles.td}>{c.ticket_count}</td>
                  <td style={styles.td}>
                    <span style={{
                      padding: "3px 10px",
                      borderRadius: 20,
                      fontSize: 12,
                      background: c.is_active ? "#dcfce7" : "#fee2e2",
                      color: c.is_active ? "#166534" : "#b91c1c",
                    }}>
                      {c.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td style={styles.td}>
                    {/* ✅ TOGGLE STATUS BUTTON */}
                    <button
                      onClick={() => toggleStatus(c.id, c.is_active)}
                      style={{
                        background: c.is_active ? "#ef4444" : "#16a34a",
                        color: "white",
                        border: "none",
                        padding: "6px 14px",
                        borderRadius: 6,
                        cursor: "pointer",
                        fontSize: 13,
                        fontWeight: "600",
                      }}
                    >
                      {c.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </AdminLayout>
  );
}

const styles = {
  table: {
    width: "100%",
    borderCollapse: "collapse",
    background: "white",
    borderRadius: 12,
    overflow: "hidden",
    boxShadow: "0 1px 4px rgba(0,0,0,0.08)",
  },
  th: {
    padding: "12px 16px",
    textAlign: "left",
    fontWeight: 600,
    fontSize: 14,
    background: "#0b2c5d",
    color: "white",
  },
  row: { borderBottom: "1px solid #f1f5f9" },
  td: { padding: "12px 16px", fontSize: 14, color: "#334155" },
  empty: { padding: "20px", textAlign: "center", color: "#64748b" },
};