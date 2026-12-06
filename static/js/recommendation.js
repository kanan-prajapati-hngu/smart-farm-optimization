
(function () {
    const STORAGE_KEY = "smartfarm.farmerInput";

    const PROFILE_FIELDS = [
        ["location", "Location"],
        ["farm_area_acres", "Farm area", " acres"],
        ["season", "Season"],
        ["soil_type", "Soil type"],
        ["soil_ph", "Soil pH"],
        ["nitrogen_kg_per_ha", "Nitrogen", " kg/ha"],
        ["phosphorus_kg_per_ha", "Phosphorus", " kg/ha"],
        ["potassium_kg_per_ha", "Potassium", " kg/ha"],
        ["water_availability", "Water"],
        ["budget_inr", "Budget"]
    ];

    function createElement(tag, className, text) {
        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;
    }

    function renderProfile() {
        const host = document.getElementById("saved-profile");

        let record = null;

        try {
            record = JSON.parse(
                localStorage.getItem(STORAGE_KEY) || "null"
            );
        } catch (error) {
            record = null;
        }

        if (!record || !record.location) {
            const heading = createElement("h2", "", "Farm Profile");

            const message = createElement(
                "p",
                "empty-note",
                "No farm input is saved in this browser yet. Submit the farm form to display your profile here."
            );

            const link = createElement(
                "a",
                "btn btn-secondary",
                "Open Farm Input"
            );

            link.href = "farm-input.html";

            host.replaceChildren(heading, message, link);
            return;
        }

        const sectionHead = createElement("div", "section-head");

        const heading = createElement(
            "h2",
            "",
            "Submitted Farm Profile"
        );

        const status = createElement(
            "p",
            "quiet",
            "Stored in this browser"
        );

        sectionHead.append(heading, status);

        const grid = createElement("div", "profile-grid");

        PROFILE_FIELDS.forEach(function (field) {
            let value = record[field[0]];

            if (value === undefined || value === null) {
                value = "Not available";
            } else if (field[0] === "budget_inr") {
                value = window.SmartFarmData.inr(value);
            } else if (field[2]) {
                value = value + field[2];
            }

            const item = document.createElement("div");

            const label = createElement("span", "", field[1]);
            const detail = createElement("strong", "", String(value));

            item.append(label, detail);
            grid.appendChild(item);
        });

        const note = createElement(
            "p",
            "quiet",
            "This profile is displayed only. It does not change the sample recommendation."
        );

        note.style.marginTop = "14px";

        host.replaceChildren(sectionHead, grid, note);
    }

    function renderReference(crops) {
        const cotton = crops.find(
            (crop) => crop.crop_name === "Cotton"
        );

        const groundnut = crops.find(
            (crop) => crop.crop_name === "Groundnut"
        );

        const host = document.getElementById("dataset-reference");

        if (!cotton || !groundnut) {
            host.textContent =
                "The sample crops were not found in the dataset.";
            return;
        }

        const data = window.SmartFarmData;

        const rows = [
            ["Cotton season", cotton.suitable_season],
            ["Cotton soil", cotton.soil_type],
            ["Cotton water", cotton.water_requirement],
            ["Cotton duration", cotton.growing_duration + " days"],
            ["Dataset yield", data.yieldText(cotton.expected_yield_per_acre)],
            ["Dataset cost", data.inr(cotton.cultivation_cost_per_acre) + " / acre"],
            ["Reference MSP", data.inr(cotton.expected_selling_price_per_quintal) + " / quintal"],
            ["Combination crop", groundnut.crop_name + ", " + groundnut.suitable_season]
        ];

        const fragment = document.createDocumentFragment();

        rows.forEach(function (item) {
            const row = createElement("div", "spec-row");

            const label = createElement("dt", "", item[0]);
            const value = createElement("dd", "", String(item[1]));

            row.append(label, value);
            fragment.appendChild(row);
        });

        host.replaceChildren(fragment);
    }

    document.addEventListener("DOMContentLoaded", function () {
        renderProfile();

        window.SmartFarmData.loadCrops()
            .then(renderReference)
            .catch(function (error) {
                document.getElementById("dataset-reference").textContent =
                    error.message || "Unable to load crop reference data.";
            });
    });
})();
