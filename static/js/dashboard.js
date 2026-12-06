(function () {
    function showError(message) {
        const root = document.getElementById("dashboard-data");
        root.innerHTML = `<section class="card state-card"><h2>Crop data is unavailable</h2><p class="quiet">${message}</p></section>`;
    }

    function render(crops) {
        const data = window.SmartFarmData;
        const seasons = [...new Set(crops.map((crop) => crop.suitable_season))];
        const lowest = crops.reduce((best, crop) => (
            crop.cultivation_cost_per_acre < best.cultivation_cost_per_acre ? crop : best
        ));
        const highestPrice = crops.reduce((best, crop) => (
            crop.expected_selling_price_per_quintal > best.expected_selling_price_per_quintal ? crop : best
        ));

        document.getElementById("metric-crops").textContent = String(crops.length);
        document.getElementById("metric-seasons").textContent = String(seasons.length);
        document.getElementById("metric-season-names").textContent = seasons.join(" and ");
        document.getElementById("metric-cost").textContent = data.inr(lowest.cultivation_cost_per_acre);
        document.getElementById("metric-cost-crop").textContent = lowest.crop_name + " per acre";
        document.getElementById("metric-price").textContent = data.inr(highestPrice.expected_selling_price_per_quintal);
        document.getElementById("metric-price-crop").textContent = highestPrice.crop_name + " per quintal";

        const body = document.getElementById("crop-overview-body");
        body.innerHTML = crops.map((crop) => `
            <tr>
                <td>
                    <div class="crop-name">
                        <img src="../static/icons/${crop.crop_name.toLowerCase()}.svg" alt="">
                        <span>${crop.crop_name}</span>
                    </div>
                </td>
                <td>${crop.suitable_season}</td>
                <td>${data.inr(crop.cultivation_cost_per_acre)}</td>
                <td>${data.yieldText(crop.expected_yield_per_acre)}</td>
            </tr>
        `).join("");
    }

    document.addEventListener("DOMContentLoaded", function () {
        window.SmartFarmData.loadCrops().then(render).catch(function (error) {
            showError(error.message);
        });
    });
})();
