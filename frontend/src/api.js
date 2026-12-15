import axios from "axios";

const http = axios.create({ baseURL: "/v2", headers: { "X-User-Email": "sagar@local" } });

export const getTree = async () => (await http.get("/domains/tree")).data;
export const listRules = async () => (await http.get("/rules")).data;
export const createRule = async (body) => (await http.post("/rules", body)).data;
export const previewRule = async (rule_query) =>
  (await http.post("/rules/preview", { rule_query })).data;

export const publishRule = async (id) => (await http.post(`/rules/${id}/publish`)).data;
export const getRun = async (id) => (await http.get(`/runs/${id}`)).data;
export const getScorecard = async (params = {}) =>
  (await http.get("/scorecard", { params })).data;
export const getAudit = async (params = {}) =>
  (await http.get("/audit", { params })).data;
export const getRunRows = async (runId, limit, offset) =>
  (await http.get(`/runs/${runId}/rows`, { params: { limit, offset } })).data;
export const errorText = (e) => {
  const d = e.response?.data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d))
    return d.map((x) => `${x.loc?.slice(1).join(".")}: ${x.msg}`).join("; ");
  return e.message;
};