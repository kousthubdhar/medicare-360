import { FormEvent, useCallback, useEffect, useState } from "react";
import toast from "react-hot-toast";
import { api, errorMessage } from "../../lib/api";
import { ROLE_LABEL } from "../../config/navigation";
import type { Role, User } from "../../types";

const STAFF_ROLES: Role[] = ["doctor", "receptionist", "pharmacist", "lab_staff"];
const EMPTY = { full_name: "", email: "", phone: "", role: "doctor" as Role, password: "" };

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    try {
      const res = await api.get<User[]>("/users");
      setUsers(res.data);
    } catch (err) {
      toast.error(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => { load(); }, [load]);

  const create = async (e: FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.post("/users", { ...form, phone: form.phone || null });
      toast.success("Staff account created");
      setShowForm(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const toggleActive = async (u: User) => {
    try {
      await api.patch(`/users/${u.id}/active`, { is_active: !u.is_active });
      toast.success(u.is_active ? "Account deactivated" : "Account activated");
      load();
    } catch (err) {
      toast.error(errorMessage(err));
    }
  };

  const shown = users.filter((u) => `${u.full_name} ${u.email} ${u.role}`.toLowerCase().includes(search.toLowerCase()));

  return (
    <div className="mx-auto max-w-6xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">Users & Staff Accounts</h1>
          <p className="text-slate-500">Create logins for your doctors and staff.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowForm(true)}>+ Add staff</button>
      </div>

      <input className="input mt-5 max-w-sm" placeholder="Search name, email or role…" value={search} onChange={(e) => setSearch(e.target.value)} />

      <div className="card mt-4 overflow-x-auto p-0">
        <table className="min-w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
            <tr><th className="px-4 py-3">Name</th><th className="px-4 py-3">Email</th><th className="px-4 py-3">Role</th><th className="px-4 py-3">Status</th><th className="px-4 py-3" /></tr>
          </thead>
          <tbody>
            {loading && <tr><td colSpan={5} className="px-4 py-8 text-center text-slate-400">Loading…</td></tr>}
            {!loading && shown.length === 0 && <tr><td colSpan={5} className="px-4 py-8 text-center text-slate-400">No users found</td></tr>}
            {shown.map((u) => (
              <tr key={u.id} className="border-b border-slate-100 last:border-0">
                <td className="px-4 py-3 font-medium">{u.full_name}</td>
                <td className="px-4 py-3 text-slate-600">{u.email}</td>
                <td className="px-4 py-3">{ROLE_LABEL[u.role]}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2 py-0.5 text-xs ${u.is_active ? "bg-green-50 text-green-700" : "bg-slate-100 text-slate-500"}`}>
                    {u.is_active ? "Active" : "Inactive"}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  {u.role !== "owner" && (
                    <button className="text-sm text-brand-600 hover:underline" onClick={() => toggleActive(u)}>
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showForm && (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-slate-900/40 p-4">
          <form onSubmit={create} className="card w-full max-w-md space-y-3">
            <h2 className="text-lg font-semibold">Add staff member</h2>
            <div><label className="label">Full name</label><input required minLength={2} className="input" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></div>
            <div><label className="label">Email</label><input required type="email" className="input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
            <div><label className="label">Phone (optional)</label><input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
            <div>
              <label className="label">Role</label>
              <select className="input" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value as Role })}>
                {STAFF_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABEL[r]}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Temporary password</label>
              <input required type="password" minLength={8} autoComplete="new-password" className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
              <p className="mt-1 text-xs text-slate-400">Min 8 chars, upper + lower case and a digit. Share it with the staff member securely.</p>
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" className="btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
              <button className="btn-primary" disabled={saving}>{saving ? "Saving…" : "Create"}</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
