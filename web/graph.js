// Draws a graph into every element with class "graph", using the JSON in its data-graph
// attribute: {nodes:[{id,label,type,url}], edges:[{source,target,type}], focus: id}.
(function () {
  function css(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
  document.querySelectorAll(".graph[data-graph]").forEach(function (el) {
    var data = JSON.parse(el.getAttribute("data-graph"));
    var topic = css("--topic"), ayah = css("--ayah"), fg = css("--fg"), line = css("--line");
    var nodes = new vis.DataSet(data.nodes.map(function (n) {
      var isTopic = n.type === "topic", isFocus = n.id === data.focus;
      return {
        id: n.id, label: n.label, url: n.url, title: n.hover || n.label,
        shape: "dot", size: isTopic ? 18 : 9, borderWidth: isFocus ? 4 : 1,
        color: { background: isTopic ? topic : ayah, border: isFocus ? fg : (isTopic ? topic : ayah) },
        font: { color: fg, size: isTopic ? 16 : 12, face: "sans-serif" }
      };
    }));
    var edges = new vis.DataSet(data.edges.map(function (e) {
      return { from: e.source, to: e.target, dashes: e.type === "ayah-ayah",
               color: { color: line, highlight: fg }, width: e.type === "ayah-ayah" ? 1.5 : 1 };
    }));
    var net = new vis.Network(el, { nodes: nodes, edges: edges }, {
      physics: { stabilization: { iterations: 200 }, barnesHut: { springLength: 110 } },
      interaction: { hover: true, tooltipDelay: 150 }
    });
    net.on("click", function (p) {
      if (p.nodes.length) { var n = nodes.get(p.nodes[0]); if (n.url) window.location.href = n.url; }
    });
  });
})();
