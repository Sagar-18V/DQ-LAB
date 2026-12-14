import { useEffect, useState } from "react";
import {
  Alert, Box, Button, Chip, Dialog, DialogContent, DialogTitle, LinearProgress,
  Paper, Table, TableBody, TableCell, TableHead, TablePagination, TableRow, Typography,
} from "@mui/material";
import { getScorecard, getRunRows } from "../api";

const PAGE = 10;

const rateColor = (rate) =>
  rate === null ? "default" : rate === 100 ? "success" : rate >= 80 ? "warning" : "error";

export default function Scorecard() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");
  const [drill, setDrill] = useState(null);
  const [page, setPage] = useState(0);
  const [data, setData] = useState({ rows: [], total: 0 });

  useEffect(() => {
    getScorecard().then(setItems).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    if (!drill) return;
    getRunRows(drill.run_id, PAGE, page * PAGE)
      .then(setData)
      .catch((e) => setError(e.message));
  }, [drill, page]);

  const openDrill = (item) => {
    setPage(0);
    setData({ rows: [], total: 0 });
    setDrill(item);
  };

  const total = items.reduce((s, i) => s + i.total_rows, 0);
  const passed = items.reduce((s, i) => s + i.passed_rows, 0);
  const overall = total ? Math.round((1000 * passed) / total) / 10 : null;
  const columns = Object.keys(data.rows[0] ?? {});

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 1 }}>Scorecard</Typography>
      <Typography variant="body2" sx={{ mb: 2 }}>
        {items.length
          ? `${items.length} published rule(s), overall pass rate ${overall}%`
          : "No published rules yet. Publish a rule first."}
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
  size="small"
  component="a"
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
  <Button component="a" href={`/v2/runs/${drill?.run_id}/export`}>
    Download CSV
  </Button>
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