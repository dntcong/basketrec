// Do thi cac luat mot tien de co lift cao nhat. Moi nhom san pham lien thong nam tren mot vong tron nho,
// nhan dat ra phia ngoai vong tron; cac nhom xep thanh hang theo chieu rong that cua khung nen chu khong bi thu nho.
import { useEffect, useMemo, useRef, useState } from "react";
import { formatDecimal } from "../lib/format.js";

const FONT = "12px Geist, system-ui, sans-serif"; // trung voi .network-label
const LINE = 14;          // chieu cao mot dong nhan
const ASCENT = 11;        // tu dinh dong toi duong chan chu
const LABEL_CHARS = 20;   // so ky tu toi da moi dong nhan, toi da hai dong
const NODE_R = 5;
const LABEL_GAP = 8;      // khoang cach nut - nhan
const GAP = 20;           // khoang cach giua cac nhom
const ARC = 56;           // khoang cach mong muon giua hai nut ke nhau tren vong tron

let measureContext;
function textWidth(text) {
  measureContext ??= document.createElement("canvas").getContext("2d");
  measureContext.font = FONT;
  return measureContext.measureText(text).width;
}

function wrapLabel(name) {
  const lines = [];
  for (const word of name.split(/\s+/)) {
    const last = lines.at(-1);
    if (last !== undefined && last.length + 1 + word.length <= LABEL_CHARS) lines[lines.length - 1] = `${last} ${word}`;
    else lines.push(word);
  }
  const shown = lines.slice(0, 2);
  if (lines.length > 2) shown[1] = `${shown[1]}…`;
  return shown.map((line) => (line.length > LABEL_CHARS ? `${line.slice(0, LABEL_CHARS - 1)}…` : line));
}

// Nhom lien thong (bo qua chieu mui ten); thu tu nut trong nhom theo duyet rong de nut ke nhau dung canh nhau
function groupNodes(nodes, edges) {
  const neighbours = new Map(nodes.map((n) => [n.id, []]));
  for (const e of edges) {
    neighbours.get(e.source).push(e.target);
    neighbours.get(e.target).push(e.source);
  }
  const seen = new Set();
  const groups = [];
  for (const start of nodes) {
    if (seen.has(start.id)) continue;
    const order = [start.id];
    seen.add(start.id);
    for (let i = 0; i < order.length; i += 1) {
      for (const next of neighbours.get(order[i])) {
        if (!seen.has(next)) { seen.add(next); order.push(next); }
      }
    }
    groups.push(order);
  }
  return groups;
}

// Dat cac nut cua mot nhom tren vong tron, nut dau o dinh; nhan huong ra ngoai theo goc cua nut.
// Ban kinh tang theo so nut nhung khong vuot qua khung (tru cho cho nhan hai ben) de chu giu nguyen co.
function placeGroup(ids, byId, frameWidth) {
  const n = ids.length;
  const labels = ids.map((id) => {
    const lines = wrapLabel(byId.get(id).name);
    return { lines, width: Math.max(...lines.map(textWidth)) };
  });
  const fit = frameWidth / 2 - LABEL_GAP - NODE_R - Math.max(...labels.map((l) => l.width));
  const radius = n === 2 ? 24 : Math.max(30, Math.min((n * ARC) / (2 * Math.PI), fit));
  const nodes = ids.map((id, k) => {
    const angle = -Math.PI / 2 + (2 * Math.PI * k) / n;
    const [cos, sin] = [Math.cos(angle), Math.sin(angle)];
    const x = radius * cos;
    const y = radius * sin;
    const { lines, width } = labels[k];
    const height = lines.length * LINE;
    let anchor = "middle";
    let left = x - width / 2;
    let top = sin < 0 ? y - LABEL_GAP - height : y + LABEL_GAP;
    if (Math.abs(cos) >= 0.35) {
      anchor = cos > 0 ? "start" : "end";
      left = cos > 0 ? x + LABEL_GAP : x - LABEL_GAP - width;
      top = y - height / 2;
    }
    const labelX = anchor === "start" ? left : anchor === "end" ? left + width : x;
    return { ...byId.get(id), x, y, lines, anchor, labelX, labelY: top + ASCENT, box: [left, top, left + width, top + height] };
  });
  const xs = nodes.flatMap((p) => [p.box[0], p.box[2], p.x - NODE_R, p.x + NODE_R]);
  const ys = nodes.flatMap((p) => [p.box[1], p.box[3], p.y - NODE_R, p.y + NODE_R]);
  const [minX, minY] = [Math.min(...xs), Math.min(...ys)];
  return { nodes, minX, minY, width: Math.max(...xs) - minX, height: Math.max(...ys) - minY };
}

// Xep cac nhom thanh hang (nhom lon truoc), moi hang canh giua theo chieu rong khung
function buildLayout(graph, frameWidth) {
  const byId = new Map(graph.nodes.map((n) => [n.id, n]));
  const groups = groupNodes(graph.nodes, graph.edges)
    .map((ids) => placeGroup(ids, byId, frameWidth))
    .sort((a, b) => b.nodes.length - a.nodes.length);
  const width = Math.max(frameWidth, ...groups.map((g) => g.width));
  const rows = [];
  for (const group of groups) {
    const row = rows.at(-1);
    if (row && row.width + GAP + group.width <= width) {
      row.items.push(group);
      row.width += GAP + group.width;
      row.height = Math.max(row.height, group.height);
    } else {
      rows.push({ items: [group], width: group.width, height: group.height });
    }
  }
  const position = new Map();
  let y = 0;
  for (const row of rows) {
    let x = (width - row.width) / 2;
    for (const group of row.items) {
      const dx = x - group.minX;
      const dy = y + (row.height - group.height) / 2 - group.minY;
      for (const node of group.nodes) {
        position.set(node.id, { ...node, x: node.x + dx, y: node.y + dy, labelX: node.labelX + dx, labelY: node.labelY + dy });
      }
      x += group.width + GAP;
    }
    y += row.height + GAP;
  }
  const links = graph.edges.map((edge) => {
    const [s, t] = [position.get(edge.source), position.get(edge.target)];
    const length = Math.hypot(t.x - s.x, t.y - s.y) || 1;
    const [ux, uy] = [(t.x - s.x) / length, (t.y - s.y) / length];
    return { ...edge, s, t, x1: s.x + ux * (NODE_R + 1), y1: s.y + uy * (NODE_R + 1), x2: t.x - ux * (NODE_R + 3), y2: t.y - uy * (NODE_R + 3) };
  });
  return { width, height: Math.max(y - GAP, 1), nodes: [...position.values()], links };
}

function useFrameWidth() {
  const ref = useRef(null);
  const [width, setWidth] = useState(0);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => setWidth(Math.floor(entry.contentRect.width)));
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  return [ref, width];
}

export function RuleNetwork({ graph }) {
  const [ref, frameWidth] = useFrameWidth();
  const [fontsReady, setFontsReady] = useState(false);
  useEffect(() => {
    let active = true;
    document.fonts.ready.then(() => active && setFontsReady(true));
    return () => { active = false; };
  }, []);
  const layout = useMemo(
    () => (frameWidth && graph.edges.length ? buildLayout(graph, frameWidth) : null),
    [graph, frameWidth, fontsReady],
  );
  const lifts = graph.edges.map((e) => e.lift);
  const [low, high] = [Math.min(...lifts), Math.max(...lifts)];
  const strokeWidth = (lift) => 1 + 2.5 * ((lift - low) / Math.max(high - low, 1e-9));

  return (
    <div ref={ref} className="network-frame">
      {!graph.edges.length && <p className="empty">Cấu hình này chưa có luật một tiền đề</p>}
      {layout && (
        <svg className="network" viewBox={`0 0 ${layout.width} ${layout.height}`} role="img"
          aria-label={`Mạng ${graph.edges.length} luật có lift cao nhất giữa ${graph.nodes.length} sản phẩm`}>
          <defs>
            <marker id="network-arrow" viewBox="0 0 8 8" refX="8" refY="4" markerWidth="8" markerHeight="8"
              markerUnits="userSpaceOnUse" orient="auto">
              <path d="M0 0L8 4L0 8z" fill="var(--rule-hue)" />
            </marker>
          </defs>
          {layout.links.map((link) => (
            <line key={link.rule_id} x1={link.x1} y1={link.y1} x2={link.x2} y2={link.y2} stroke="var(--rule-hue)"
              strokeOpacity="0.75" strokeWidth={strokeWidth(link.lift)} markerEnd="url(#network-arrow)">
              <title>{`${link.s.name} → ${link.t.name}: lift ${formatDecimal(link.lift, 2)}, confidence ${formatDecimal(link.confidence * 100, 1)}%`}</title>
            </line>
          ))}
          {layout.nodes.map((node) => (
            <g key={node.id}>
              <circle cx={node.x} cy={node.y} r={NODE_R} fill="var(--surface)" stroke="var(--text)" strokeWidth="1.5" />
              <text x={node.labelX} y={node.labelY} textAnchor={node.anchor} className="network-label">
                {node.lines.map((line, i) => <tspan key={i} x={node.labelX} dy={i === 0 ? 0 : LINE}>{line}</tspan>)}
              </text>
              <title>{`${node.name} (${node.department})`}</title>
            </g>
          ))}
        </svg>
      )}
    </div>
  );
}
