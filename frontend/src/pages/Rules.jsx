import { useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, Chip, Dialog, DialogActions, DialogContent, DialogTitle,
  MenuItem, Paper, Table, TableBody, TableCell, TableHead, TableRow, TextField, Typography,
} from "@mui/material";
import { getTree, listRules, createRule, previewRule, publishRule, getRun , errorText} from "../api";

const EMPTY = { rule_name: "", rule_query: "", domainId: "", kpiId: "", source_table: "" };

export default function Rules() {
  const [rows, setRows] = useState([]);
  const [tree, setTree] = useState([]);
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const [preview, setPreview] = useState(null);
  const [previewError, setPreviewError] = useState("");
  const [runs, setRuns] = useState({});

  const load = () =>
    Promise.all([listRules(), getTree()])
      .then(([r, t]) => { setRows(r); setTree(t); })
      .catch((e) => setError(e.message));

  useEffect(() => { load(); }, []);

  const kpiNames = useMemo(() => {
    const m = {};
    tree.forEach((d) => d.kpis.forEach((k) => { m[k.id] = `${d.name} / ${k.name}`; }));
    return m;
  }, [tree]);

  const kpis = tree.find((d) => d.id === form.domainId)?.kpis ?? [];

  const save = async () => {
    try {
      await createRule({
        rule_name: form.rule_name,
        rule_query: form.rule_query,
        kpi_id: form.kpiId,
        source_table: form.source_table.trim(),
      });
      setOpen(false);
      setForm(EMPTY);
      setPreview(null);
      setPreviewError("");
      setError("");
      load();
    } catch (e) {
      setError(errorText(e));
    }
  };

  const runPreview = async () => {
    try {
      setPreview(await previewRule(form.rule_query));
      setPreviewError("");
    } catch (e) {
      setPreview(null);
      setPreviewError(errorText(e));
    }
  };

  const publish = async (ruleId) => {
    try {
      let run = await publishRule(ruleId);
      setRuns((m) => ({ ...m, [ruleId]: run }));
      while (run.status === "queued" || run.status === "running") {
        await new Promise((r) => setTimeout(r, 1000));
        run = await getRun(run.id);
        setRuns((m) => ({ ...m, [ruleId]: run }));
      }
      load();
    } catch (e) {
      setError(errorText(e));
    }
  };

  return (
    <Box>
      <Box sx={{ display: "flex", justifyContent: "space-between", mb: 2 }}>
        <Typography variant="h5">Rules</Typography>
        <Button variant="contained" onClick={() => setOpen(true)}>New rule</Button>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Paper>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Name</TableCell>
              <TableCell>Domain / KPI</TableCell>
              <TableCell>SQL</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Last publish</TableCell>
              <TableCell />
              <TableCell>Created</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((r) => (
              <TableRow key={r.id}>
                <TableCell>{r.rule_name}</TableCell>
                <TableCell>{kpiNames[r.kpi_id] ?? "-"}</TableCell>
                <TableCell sx={{ fontFamily: "monospace" }}>{r.rule_query}</TableCell>
                <TableCell><Chip size="small" label={r.status} /></TableCell>
                <TableCell>
                  {runs[r.id] && (
                    <Chip
                      size="small"
                      title={runs[r.id].error || ""}
                      label={
                        runs[r.id].status === "succeeded"
                          ? `succeeded: ${runs[r.id].failed_rows}/${runs[r.id].total_rows} failed`
                          : runs[r.id].status
                      }
                    />
                  )}
                </TableCell>
                <TableCell>
                  <Button size="small" onClick={() => publish(r.id)}>Publish</Button>
                </TableCell>
                <TableCell>{new Date(r.created_at).toLocaleString()}</TableCell>
              </TableRow>
            ))}
            {!rows.length && (
              <TableRow><TableCell colSpan={7}>No rules yet</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </Paper>

      <Dialog open={open} onClose={() => setOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>New rule</DialogTitle>
        <DialogContent sx={{ display: "grid", gap: 2, pt: "8px !important" }}>
          <TextField
            select label="Domain" value={form.domainId}
            onChange={(e) => setForm({ ...form, domainId: e.target.value, kpiId: "" })}
          >
            {tree.map((d) => <MenuItem key={d.id} value={d.id}>{d.name}</MenuItem>)}
          </TextField>
          <TextField
            select label="KPI" value={form.kpiId} disabled={!form.domainId}
            onChange={(e) => setForm({ ...form, kpiId: e.target.value })}
          >
            {kpis.map((k) => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
          </TextField>
          <TextField
            label="Source table (used for the total row count)"
            helperText="Table name only, for example lead_times"
            value={form.source_table}
            onChange={(e) => setForm({ ...form, source_table: e.target.value })}
          />
          <TextField
            label="Rule name" value={form.rule_name}
            onChange={(e) => setForm({ ...form, rule_name: e.target.value })}
          />
          <TextField
            label="Rule SQL (rows returned = FAIL)"
            multiline minRows={4} value={form.rule_query}
            onChange={(e) => setForm({ ...form, rule_query: e.target.value })}
          />
          {previewError && <Alert severity="error">{previewError}</Alert>}
          {preview && (
            <Box>
              <Typography variant="body2" sx={{ mb: 1 }}>
                {preview.total_failing} failing row(s); showing {preview.rows.length}
              </Typography>
              {preview.rows.length > 0 && (
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      {preview.columns.map((c) => <TableCell key={c}>{c}</TableCell>)}
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {preview.rows.map((r, i) => (
                      <TableRow key={i}>
                        {preview.columns.map((c) => (
                          <TableCell key={c}>{String(r[c] ?? "NULL")}</TableCell>
                        ))}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={runPreview} disabled={!form.rule_query}>Preview</Button>
          <Button
            variant="contained" onClick={save}
            disabled={!form.kpiId || !form.source_table || !form.rule_name || !form.rule_query}
          >
            Save
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}