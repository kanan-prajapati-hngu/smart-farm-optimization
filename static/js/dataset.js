(function () {
    const COLUMNS = [
        "crop_name",
        "suitable_season",
        "soil_type",
        "cultivation_cost_per_acre",
        "expected_yield_per_acre",
        "water_requirement",
        "growing_duration",
        "expected_selling_price_per_quintal"
    ];

    function parseCsv(text) {
        const lines = text.replace(/^\uFEFF/, "").trim().split(/\r?\n/);
        const header = lines[0].split(",").map((item) => item.trim());
        const headerMatches = header.length === COLUMNS.length && header.every((item, index) => item === COLUMNS[index]);
        if (!headerMatches) {
            throw new Error("The crop file header does not match the required columns.");
        }

        const crops = lines.slice(1).filter(Boolean).map((line, index) => {
            const parts = line.split(",").map((item) => item.trim());
            if (parts.length !== COLUMNS.length || parts.some((item) => item === "")) {
                throw new Error("Crop row " + (index + 2) + " is incomplete.");
            }
            const crop = {};
            COLUMNS.forEach((key, column) => {
                crop[key] = parts[column];
            });
            crop.cultivation_cost_per_acre = Number(crop.cultivation_cost_per_acre);
            crop.expected_yield_per_acre = Number(crop.expected_yield_per_acre);
            crop.growing_duration = Number(crop.growing_duration);
            crop.expected_selling_price_per_quintal = Number(crop.expected_selling_price_per_quintal);
            const numbers = [
                crop.cultivation_cost_per_acre,
                crop.expected_yield_per_acre,
                crop.growing_duration,
                crop.expected_selling_price_per_quintal
            ];
            if (numbers.some((value) => !Number.isFinite(value))) {
                throw new Error("Crop row " + (index + 2) + " has a value that is not numeric.");
            }
            return crop;
        });

        if (crops.length !== 5) {
            throw new Error("The crop file must contain exactly five crops.");
        }
        return crops;
    }

    async function loadCrops() {
        const response = await fetch("/static/data/crops.csv", { cache: "no-store" });
        if (!response.ok) {
            throw new Error("The crop dataset could not be opened.");
        }
        return parseCsv(await response.text());
    }

    function inr(value) {
        return new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 0
        }).format(value);
    }

    function yieldText(value) {
        return new Intl.NumberFormat("en-IN", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(value) + " q/acre";
    }

    window.SmartFarmData = {
        loadCrops: loadCrops,
        inr: inr,
        yieldText: yieldText
    };
})();

