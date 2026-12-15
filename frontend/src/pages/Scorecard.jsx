import { useEffect, useState } from "react";
import {
  Alert, Box, Button, Chip, Dialog, DialogContent, DialogTitle, FormControlLabel,
  LinearProgress, MenuItem, Paper, Switch, Table, TableBody, TableCell, TableHead,
  TablePagination, TableRow, TextField, Typography,
} from "@mui/material";
import { getScorecard, getRunRows, getTree, errorText } from "../api";

const PAGE = 10;
const EMPTY_FILTERS = { domainId: "", kpiId: "", q: "", failingOnly: false };

const rateColor = (rate) =>
  rate === null ? "default" : rate === 100 ? "success" : rate >= 80 ? "warning" : "error";

export default function Scorecard() {
  const [tree, setTree] = useState([]);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");
  const [drill, setDrill] = useState(null);
  const [page, setPage] = useState(0);
  const [data, setData] = useState({ rows: [], total: 0 });

  useEffect(() => {
    getTree().then(setTree).catch((e) => setError(errorText(e)));
  }, []);

  useEffect(() => {
    const params = {};
    if (filters.domainId !== "") params.domain_id = filters.domainId;
    if (filters.kpiId !== "") params.kpi_id = filters.kpiId;
    if (filters.q) params.q = filters.q;
    if (filters.failingOnly) params.failing_only = true;
    getScorecard(params)
      .then((d) => { setItems(d); setError(""); })
      .catch((e) => setError(errorText(e)));
  }, [filters]);

  useEffect(() => {
    if (!drill) return;
    getRunRows(drill.run_id, PAGE, page * PAGE)
      .then(setData)
      .catch((e) => setError(errorText(e)));
  }, [drill, page]);

  const openDrill = (item) => {
    setPage(0);
    setData({ rows: [], total: 0 });
    setDrill(item);
  };

  const kpis = tree.find((d) => d.id === filters.domainId)?.kpis ?? [];
  const total = items.reduce((s, i) => s + i.total_rows, 0);
  const passed = items.reduce((s, i) => s + i.passed_rows, 0);
  const overall = total ? Math.round((1000 * passed) / total) / 10 : null;
  const columns = Object.keys(data.rows[0] ?? {});

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 1 }}>Scorecard</Typography>

      <Box sx={{ display: "flex", gap: 2, mb: 2, alignItems: "center", flexWrap: "wrap" }}>
        <TextField
          select size="small" label="Domain" sx={{ minWidth: 180 }}
          value={filters.domainId}
          onChange={(e) => setFilters({ ...filters, domainId: e.target.value, kpiId: "" })}
        >
          <MenuItem value="">All</MenuItem>
          {tree.map((d) => <MenuItem key={d.id} value={d.id}>{d.name}</MenuItem>)}
        </TextField>
        <TextField
          select size="small" label="KPI" sx={{ minWidth: 180 }}
          value={filters.kpiId} disabled={!filters.domainId}
          onChange={(e) => setFilters({ ...filters, kpiId: e.target.value })}
        >
          <MenuItem value="">All</MenuItem>
          {kpis.map((k) => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
        </TextField>
        <TextField
          size="small" label="Rule name" value={filters.q}
          onChange={(e) => setFilters({ ...filters, q: e.target.value })}
        />
        <FormControlLabel
          label="Failing only"
          control={
            <Switch
              checked={filters.failingOnly}
              onChange={(e) => setFilters({ ...filters, failingOnly: e.target.checked })}
            />
          }
        />
        <Button onClick={() => setFilters(EMPTY_FILTERS)}>Clear</Button>
      </Box>

      <Typography variant="body2" sx={{ mb: 2 }}>
        {items.length
          ? `${items.length} rule(s), overall pass rate ${overall}%`
          : "No published rules match."}
      </Typography>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Paper>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Rule</TableCell>
              <TableCell>Domain / KPI</TableCell>
              <TableCell align="right">Total</TableCell>
              <TableCell align="right">Passed</TableCell>
              <TableCell align="right">Failed</TableCell>
              <TableCell sx={{ width: 220 }}>Pass rate</TableCell>
              <TableCell />
            </TableRow>
          </TableHead>
          <TableBody>
            {items.map((i) => (
              <TableRow key={i.rule_id}>
                <TableCell>{i.rule_name}</TableCell>
                <TableCell>{i.domain ? `${i.domain} / ${i.kpi}` : "-"}</TableCell>
                <TableCell align="right">{i.total_rows}</TableCell>
                <TableCell align="right">{i.passed_rows}</TableCell>
                <TableCell align="right">{i.failed_rows}</TableCell>
                <TableCell>
                  <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                    <LinearProgress
                      variant="determinate"
                      value={i.pass_rate ?? 0}
                      color={rateColor(i.pass_rate)}
                      sx={{ flexGrow: 1, height: 8, borderRadius: 4 }}
                    />
                    <Chip size="small" color={rateColor(i.pass_rate)} label={`${i.pass_rate ?? "-"}%`} />
                  </Box>
                </TableCell>
                <TableCell>
                  <Button size="small" disabled={!i.failed_rows} onClick={() => openDrill(i)}>
                    Failing rows
                  </Button>
                  <Button
                    size="small" component="a"
                    href={`/v2/runs/${i.run_id}/export`}
                    disabled={!i.failed_rows}
                  >
                    CSV
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </Paper>

      <Dialog open={!!drill} onClose={() => setDrill(null)} fullWidth maxWidth="md">
        <DialogTitle sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          Failing rows: {drill?.rule_name}
          <Button component="a" href={`/v2/runs/${drill?.run_id}/export`}>Download CSV</Button>
        </DialogTitle>
        <DialogContent>
          <Table size="small">
            <TableHead>
              <TableRow>
                {columns.map((c) => <TableCell key={c}>{c}</TableCell>)}
              </TableRow>
            </TableHead>
            <TableBody>
              {data.rows.map((r, idx) => (
                <TableRow key={idx}>
                  {columns.map((c) => (
                    <TableCell key={c}>{String(r[c] ?? "NULL")}</TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <TablePagination
            component="div"
            count={data.total}
            page={page}
            onPageChange={(_, p) => setPage(p)}
            rowsPerPage={PAGE}
            rowsPerPageOptions={[PAGE]}
          />
        </DialogContent>
      </Dialog>
    </Box>
  );
}
