const http = require("http");

const TARGET = "https://api.upstage.ai";
const PORT = Number(process.env.UPSTAGE_PROXY_PORT || 11435);

const server = http.createServer((req, res) => {
  const chunks = [];
  req.on("data", (chunk) => chunks.push(chunk));
  req.on("end", async () => {
    try {
      const bodyText = Buffer.concat(chunks).toString("utf8");
      let body = bodyText;

      if (bodyText && req.headers["content-type"]?.includes("application/json")) {
        const json = JSON.parse(bodyText);
        delete json.store;
        body = JSON.stringify(json);
      }

      const headers = { ...req.headers };
      delete headers.host;
      headers["content-length"] = Buffer.byteLength(body);

      const upstream = await fetch(new URL(req.url || "/", TARGET), {
        method: req.method,
        headers,
        body: req.method === "GET" || req.method === "HEAD" ? undefined : body,
      });

      const resHeaders = Object.fromEntries(upstream.headers);
      // fetch already decoded the body; forwarding these would corrupt the response
      delete resHeaders["content-encoding"];
      delete resHeaders["content-length"];
      delete resHeaders["transfer-encoding"];
      res.writeHead(upstream.status, resHeaders);
      if (upstream.body) {
        const reader = upstream.body.getReader();
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          res.write(Buffer.from(value));
        }
      }
      res.end();
    } catch (error) {
      res.writeHead(502, { "content-type": "application/json" });
      res.end(JSON.stringify({ error: String(error?.message || error) }));
    }
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.error(`Upstage proxy listening on http://127.0.0.1:${PORT}/v1`);
});
