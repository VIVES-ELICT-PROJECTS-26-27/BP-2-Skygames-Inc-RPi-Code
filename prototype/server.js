const express = require("express");
const http = require("http");
const path = require("path");
const { WebSocketServer } = require("ws");

const PORT = process.env.PORT || 8080;
const TOKEN = process.env.INGEST_TOKEN || "dev-token";   // zet dit in Azure App Settings
const BUSY_LIMIT = 512 * 1024;                           // sla frames over als een client achterloopt

const app = express();
app.use(express.static(path.join(__dirname, "public")));
const server = http.createServer(app);
const wss = new WebSocketServer({ noServer: true });

const viewers = new Set();
let model = null;

// /view = kijkers (open), /ingest = zender (token), /model = beeldherkenning (token)
server.on("upgrade", (req, socket, head) => {
  const url = new URL(req.url, "http://localhost");
  const role = url.pathname.slice(1);
  const needsToken = role === "ingest" || role === "model";
  const valid = role === "view" || needsToken;
  if (!valid || (needsToken && url.searchParams.get("token") !== TOKEN)) {
    socket.write("HTTP/1.1 401 Unauthorized\r\n\r\n");
    return socket.destroy();
  }
  wss.handleUpgrade(req, socket, head, (ws) => { ws.role = role; wss.emit("connection", ws); });
});

wss.on("connection", (ws) => {
  if (ws.role === "view") {
    viewers.add(ws);
    ws.on("close", () => viewers.delete(ws));
  }
  if (ws.role === "model") {
    model = ws;
    ws.on("message", (data, isBinary) => {              // detecties (JSON) naar alle kijkers
      if (isBinary) return;
      const msg = data.toString();
      for (const v of viewers) if (v.readyState === 1) v.send(msg);
    });
    ws.on("close", () => { if (model === ws) model = null; });
  }
  if (ws.role === "ingest") {
    ws.on("message", (data, isBinary) => {              // JPEG-frame (binair) of detecties (JSON) van de zender
      if (!isBinary) {
        const msg = data.toString();
        for (const v of viewers) if (v.readyState === 1) v.send(msg);
        return;
      }
      for (const v of viewers)
        if (v.readyState === 1 && v.bufferedAmount < BUSY_LIMIT) v.send(data, { binary: true });
      if (model && model.readyState === 1 && model.bufferedAmount < BUSY_LIMIT)
        model.send(data, { binary: true });
    });
  }
});

// houd verbindingen open (Azure sluit idle verbindingen na ~230 s)
setInterval(() => wss.clients.forEach((c) => c.readyState === 1 && c.ping()), 30000);

server.listen(PORT, () => console.log("Luistert op poort " + PORT));
