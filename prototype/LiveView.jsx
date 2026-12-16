import { useEffect, useRef, useState } from "react";

/**
 * Toont de live stream met detecties.
 * <LiveView url="wss://<backend>.azurewebsites.net/view" />
 */
export default function LiveView({ url }) {
  const canvasRef = useRef(null);
  const [status, setStatus] = useState("Verbinden…");

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    let ws, retry, bitmap = null, boxes = [], boxTime = 0, closed = false;

    const draw = () => {
      if (!bitmap) return;
      canvas.width = bitmap.width;
      canvas.height = bitmap.height;
      ctx.drawImage(bitmap, 0, 0);
      if (performance.now() - boxTime > 1500) return; // verouderde detecties niet tonen
      ctx.lineWidth = 3;
      ctx.font = "16px sans-serif";
      for (const d of boxes) {
        const [x, y, w, h] = d.box; // genormaliseerd 0..1
        const px = x * canvas.width, py = y * canvas.height;
        ctx.strokeStyle = ctx.fillStyle = "#00e676";
        ctx.strokeRect(px, py, w * canvas.width, h * canvas.height);
        ctx.fillText(`${d.label} ${(d.score * 100).toFixed(0)}%`, px + 4, Math.max(16, py - 6));
      }
    };

    const connect = () => {
      ws = new WebSocket(url);
      ws.binaryType = "blob";
      ws.onopen = () => setStatus("Verbonden");
      ws.onclose = () => {
        if (closed) return;
        setStatus("Verbroken, opnieuw proberen…");
        retry = setTimeout(connect, 2000);
      };
      ws.onmessage = async (e) => {
        if (typeof e.data === "string") {
          try {
            boxes = JSON.parse(e.data).detecties || [];
            boxTime = performance.now();
          } catch { /* negeer */ }
        } else {
          const next = await createImageBitmap(e.data);
          if (closed) { next.close(); return; }
          if (bitmap) bitmap.close();
          bitmap = next;
          draw();
        }
      };
    };

    connect();
    return () => {
      closed = true;
      clearTimeout(retry);
      if (ws) ws.close();
      if (bitmap) bitmap.close();
    };
  }, [url]);

  return (
    <div>
      <canvas ref={canvasRef} width={640} height={480}
              style={{ maxWidth: "100%", background: "#000" }} />
      <div>{status}</div>
    </div>
  );
}
