import { createServer } from "node:http";
import { readFile } from "node:fs/promises";

const html = await readFile(new URL("../index.html", import.meta.url));

createServer((request, response) => {
  if (request.url === "/" || request.url === "/index.html") {
    response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    response.end(html);
    return;
  }
  response.writeHead(404);
  response.end();
}).listen(4170, "127.0.0.1");
