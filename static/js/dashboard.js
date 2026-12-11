(function () {
    document.addEventListener("DOMContentLoaded", function () {
        const dataNode = document.getElementById("profit-chart-data");
        const chart = document.getElementById("profit-chart");
        if (!dataNode || !chart) return;
        let rows = [];
        try { rows = JSON.parse(dataNode.textContent || "[]"); }
        catch (error) { console.error("Invalid dashboard chart data", error); return; }
        if (!rows.length) return;
        const maxProfit = Math.max(1, ...rows.map(row => Number(row.profit) || 0));
        rows.forEach(function (row) {
            const wrapper = document.createElement("div");
            wrapper.className = "mb-2";
            const label = document.createElement("div");
            label.className = "d-flex justify-content-between gap-2 small mb-1";
            const crop = document.createElement("strong");
            crop.textContent = String(row.crop);
            const amount = document.createElement("span");
            amount.textContent = "₹" + new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 }).format(Number(row.profit) || 0);
            label.append(crop, amount);
            const track = document.createElement("div");
            track.style.cssText = "height:10px;background:#e8efe9;border-radius:99px;overflow:hidden";
            const bar = document.createElement("div");
            const width = Math.max(0, Math.min(100, (Number(row.profit) || 0) / maxProfit * 100));
            bar.style.cssText = `height:10px;width:${width}%;background:#238449;border-radius:99px`;
            track.appendChild(bar);
            wrapper.append(label, track);
            chart.appendChild(wrapper);
        });
    });
})();
