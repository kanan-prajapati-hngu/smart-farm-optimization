
(function () {
    const state = {
        crops: [],
        query: "",
        season: "All"
    };

    function showError(message) {
        const results = document.getElementById("crop-results");

        const section = document.createElement("section");
        section.className = "card state-card";

        const heading = document.createElement("h2");
        heading.textContent = "Crop data is unavailable";

        const paragraph = document.createElement("p");
        paragraph.className = "quiet";
        paragraph.textContent = message || "Please check the crop dataset.";

        section.append(heading, paragraph);
        results.replaceChildren(section);
    }

    function matches(crop) {
        const query = state.query.trim().toLowerCase();

        const seasonMatches =
            state.season === "All" ||
            crop.suitable_season === state.season;

        if (!seasonMatches) return false;
        if (!query) return true;

        const haystack = [
            crop.crop_name,
            crop.suitable_season,
            crop.soil_type,
            crop.water_requirement
        ].join(" ").toLowerCase();

        return haystack.includes(query);
    }

    function render() {
        const data = window.SmartFarmData;
        const visible = state.crops.filter(matches);

        const count = document.getElementById("crop-count");
        const results = document.getElementById("crop-results");

        count.textContent =
            visible.length + (visible.length === 1 ? " crop" : " crops");

        if (!visible.length) {
            const section = document.createElement("section");
            section.className = "card state-card";

            const heading = document.createElement("h2");
            heading.textContent = "No matching crop";

            const paragraph = document.createElement("p");
            paragraph.className = "quiet";
            paragraph.textContent =
                "Try another crop name, soil type or season. The reference dataset contains five crops.";

            section.append(heading, paragraph);
            results.replaceChildren(section);
            return;
        }

        const grid = document.createElement("div");
        grid.className = "crop-grid";

        visible.forEach(function (crop) {
            const article = document.createElement("article");
            article.className = "card crop-card";

            const top = document.createElement("div");
            top.className = "crop-card-top";

            const title = document.createElement("div");
            title.className = "crop-title";

            const img = document.createElement("img");
            img.src = "/static/icons/" + crop.crop_name.toLowerCase() + ".svg";
            img.alt = "";
            img.loading = "lazy";

            const heading = document.createElement("h2");
            heading.textContent = crop.crop_name;

            title.append(img, heading);

            const season = document.createElement("span");
            season.className = "season-pill";
            season.textContent = crop.suitable_season;

            top.append(title, season);

            const specs = document.createElement("dl");
            specs.className = "spec-list";

            const rows = [
                ["Soil type", crop.soil_type],
                ["pH suitability", crop.ph_status === "verified"
                    ? crop.ph_min + "–" + crop.ph_max + " (verified)"
                    : crop.ph_status === "provisional"
                        ? "Provisional — not used for filtering"
                        : "Unknown — verified range unavailable"],
                ["Cultivation cost", data.inr(crop.cultivation_cost_per_acre) + " / acre"],
                ["Expected yield", data.yieldText(crop.expected_yield_per_acre)],
                ["Water requirement", crop.water_requirement],
                ["Growing duration", crop.growing_duration + " days"],
                ["Reference MSP", data.inr(crop.expected_selling_price_per_quintal) + " / quintal"]
            ];

            rows.forEach(function (item) {
                const row = document.createElement("div");
                row.className = "spec-row";

                const term = document.createElement("dt");
                term.textContent = item[0];

                const value = document.createElement("dd");
                value.textContent = item[1];

                row.append(term, value);
                specs.appendChild(row);
            });

            article.append(top, specs);
            grid.appendChild(article);
        });

        results.replaceChildren(grid);
    }

    document.addEventListener("DOMContentLoaded", function () {
        const search = document.getElementById("crop-search");
        const seasons = document.getElementById("season-filter");

        search.addEventListener("input", function () {
            state.query = search.value;
            render();
        });

        seasons.addEventListener("click", function (event) {
            const button = event.target.closest("button[data-season]");

            if (!button) return;

            state.season = button.dataset.season;

            seasons.querySelectorAll("button").forEach(function (item) {
                item.setAttribute(
                    "aria-pressed",
                    item === button ? "true" : "false"
                );
            });

            render();
        });

        window.SmartFarmData.loadCrops()
            .then(function (crops) {
                state.crops = crops;
                render();
            })
            .catch(function (error) {
                showError(error.message);
            });
    });
})();

