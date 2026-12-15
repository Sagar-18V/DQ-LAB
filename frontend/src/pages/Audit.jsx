import { useEffect, useState } from "react";
import {
  Alert, Box, Chip, FormControlLabel, Paper, Switch, Table, TableBody, TableCell,
  TableHead, TablePagination, TableRow, TextField, Tooltip, Typography,
} from "@mui/material";
import { getAudit, errorText } from "../api";

const PAGE = 15;
const statusColor = (s) => (s >= 500 ? "error" : s >= 400 ? "warning" : "success");

export default function Audit() {
  const [data, setData] = useState({ total: 0, rows: [] });
  const [page, setPage] = useState(0);
  const [email, setEmail] = useState("");
  const [errorsOnly, setErrorsOnly] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const params = { limit: PAGE, offset: page * PAGE };
    if (email) params.email = email;
    if (errorsOnly) params.errors_only = true;
    getAudit(params)
      .then((d) => { setData(d); setError(""); })
      .catch((e) => setError(errorText(e)));
  }, [page, email, errorsOnly]);

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 2 }}>Audit log</Typography>

      <Box sx={{ display: "flex", gap: 2, mb: 2, alignItems: "center" }}>
        <TextField
          size="small" label="User" value={email}
          onChange={(e) => { setEmail(e.target.value); setPage(0); }}
        />
        <FormControlLabel
          label="Errors only"
          control={
            <Switch
              checked={errorsOnly}
              onChange={(e) => { setErrorsOnly(e.target.checked); setPage(0); }}
            />
          }
        />
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Paper>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Time</TableCell>
              <TableCell>User</TableCell>
              <TableCell>Method</TableCell>
              <TableCell>Path</TableCell>
              <TableCell>Status</TableCell>
              <TableCell align="right">ms</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {data.rows.map((r) => (
              <TableRow key={r.id}>
                <TableCell>{new Date(r.created_at).toLocaleString()}</TableCell>
                <TableCell>{r.email}</TableCell>
                <TableCell>{r.method}</TableCell>
                <TableCell sx={{ fontFamily: "monospace" }}>
                  <Tooltip title={r.input || "no body"}>
                    <span>{r.api}{r.query_string ? `?${r.query_string}` : ""}</span>
                  </Tooltip>
                </TableCell>
                <TableCell>
                  <Chip size="small" color={statusColor(r.status_code)} label={r.status_code} />
                </TableCell>
                <TableCell align="right">{r.duration_ms}</TableCell>
              </TableRow>
            ))}
            {!data.rows.length && (
              <TableRow><TableCell colSpan={6}>No audit entries</TableCell></TableRow>
            )}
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
      </Paper>
    </Box>
  );
}
