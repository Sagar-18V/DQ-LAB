import { useState } from "react";
import { AppBar, Container, Tab, Tabs, Toolbar, Typography } from "@mui/material";
import Rules from "./pages/Rules";
import Scorecard from "./pages/Scorecard";
import Audit from "./pages/Audit";

const PAGES = [<Rules key="r" />, <Scorecard key="s" />, <Audit key="a" />];

export default function App() {
  const [tab, setTab] = useState(0);
  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ mr: 4 }}>DQ Lab</Typography>
          <Tabs
            value={tab}
            onChange={(_, v) => setTab(v)}
            textColor="inherit"
            indicatorColor="secondary"
          >
            <Tab label="Rules" />
            <Tab label="Scorecard" />
            <Tab label="Audit" />
          </Tabs>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 3 }}>{PAGES.at(tab)}</Container>
    </>
  );
}
