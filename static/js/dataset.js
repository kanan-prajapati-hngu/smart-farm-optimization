(function () {
    const COLUMNS = [
        "crop_name",
        "suitable_season",
        "soil_type",
        "cultivation_cost_per_acre",
        "expected_yield_per_acre",
        "water_requirement",
        "growing_duration",
        "expected_selling_price_per_quintal",
        "ph_min",
        "ph_max",
        "ph_status",
        "ph_source"
    ];

    const PH_STATUSES = ["verified", "provisional", "unavailable"];

    function parseCsv(text) {
        const lines = text.replace(/^\uFEFF/, "").trim().split(/\r?\n/);
        const header = lines[0].split(",").map((item) => item.trim());
        const headerMatches = header.length === COLUMNS.length && header.every((item, index) => item === COLUMNS[index]);
        if (!headerMatches) {
            throw new Error("The crop file header does not match the required columns.");
        }

        const crops = lines.slice(1).filter(Boolean).map((line, index) => {
            const parts = line.split(",").map((item) => item.trim());
            if (parts.length !== COLUMNS.length || parts.slice(0, 8).some((item) => item === "") || parts[10] === "") {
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

            const numericValues = [
                crop.cultivation_cost_per_acre,
                crop.expected_yield_per_acre,
                crop.growing_duration,
                crop.expected_selling_price_per_quintal
            ];
            if (numericValues.some((value) => !Number.isFinite(value))) {
                throw new Error("Crop row " + (index + 2) + " has a value that is not numeric.");
            }

            if (!PH_STATUSES.includes(crop.ph_status)) {
                throw new Error("Crop row " + (index + 2) + " has an invalid pH status.");
            }

            crop.ph_min = crop.ph_min === "" ? null : Number(crop.ph_min);
            crop.ph_max = crop.ph_max === "" ? null : Number(crop.ph_max);

            if (crop.ph_status === "verified") {
                if (!Number.isFinite(crop.ph_min) || !Number.isFinite(crop.ph_max) ||
                    crop.ph_min < 0 || crop.ph_max > 14 || crop.ph_min > crop.ph_max || !crop.ph_source) {
                    throw new Error("Crop row " + (index + 2) + " has incomplete or invalid verified pH data.");
                }
            } else if (crop.ph_status === "unavailable" &&
                (crop.ph_min !== null || crop.ph_max !== null || crop.ph_source !== "")) {
                throw new Error("Crop row " + (index + 2) + " must not contain pH thresholds or a source when pH status is unavailable.");
            } else if (crop.ph_status === "provisional" &&
                ((crop.ph_min === null) !== (crop.ph_max === null) ||
                 (crop.ph_min !== null && (!Number.isFinite(crop.ph_min) || !Number.isFinite(crop.ph_max) || crop.ph_min < 0 || crop.ph_max > 14 || crop.ph_min > crop.ph_max)))) {
                throw new Error("Crop row " + (index + 2) + " has invalid provisional pH data.");
            }

            return crop;
        });

        if (crops.length !== 5) {
            throw new Error("The crop file must contain exactly five crops.");
        }
        return crops;
    }

    function evaluatePhSuitability(crop, farmerPh) {
        const ph = farmerPh === null || farmerPh === undefined || farmerPh === ""
            ? NaN
            : Number(farmerPh);

        if (!Number.isFinite(ph) || ph < 0 || ph > 14) {
            return { status: "unknown", reason: "A valid farmer soil pH value is not available." };
        }

        if (!crop || crop.ph_status !== "verified" ||
            !Number.isFinite(crop.ph_min) || !Number.isFinite(crop.ph_max) ||
            !crop.ph_source || crop.ph_min > crop.ph_max) {
            return { status: "unknown", reason: "No verified pH suitability range is available for this crop." };
        }

        if (ph >= crop.ph_min && ph <= crop.ph_max) {
            return {
                status: "suitable",
                reason: "The soil pH is within the verified crop range.",
                range: { min: crop.ph_min, max: crop.ph_max },
                source: crop.ph_source
            };
        }

        return {
            status: "unsuitable",
            reason: "The soil pH is outside the verified crop range.",
            range: { min: crop.ph_min, max: crop.ph_max },
            source: crop.ph_source
        };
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
        parseCsv: parseCsv,
        evaluatePhSuitability: evaluatePhSuitability,
        inr: inr,
        yieldText: yieldText
    };
})();
