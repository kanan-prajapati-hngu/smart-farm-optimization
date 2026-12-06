(function () {
    const STORAGE_KEY = "smartfarm.farmerInput";

    const SOILS = ["Sandy", "Sandy loam", "Loam", "Clay loam", "Clay", "Medium black", "Black"];
    const SEASONS = ["Kharif", "Rabi", "Summer"];
    const WATER = ["Rainfed", "Limited irrigation", "Assured irrigation"];

    function numberValue(input) {
        if (input.value.trim() === "") {
            return null;
        }
        const value = Number(input.value);
        return Number.isFinite(value) ? value : NaN;
    }

    function setError(field, message) {
        const wrap = field.closest(".field");
        const error = wrap.querySelector(".field-error");
        wrap.classList.toggle("is-invalid", Boolean(message));
        error.textContent = message || "";
    }

    function clearErrors(form) {
        form.querySelectorAll(".field").forEach(function (field) {
            field.classList.remove("is-invalid");
            field.querySelector(".field-error").textContent = "";
        });
    }

    function validate(form) {
        const values = {};
        let valid = true;

        function fail(input, message) {
            setError(input, message);
            valid = false;
        }

        const location = form.location.value.trim();
        const locationPattern = /^[A-Za-z0-9][A-Za-z0-9 ,.'/-]{1,79}$/;
        if (!location) {
            fail(form.location, "Enter the village, taluka or district.");
        } else if (!locationPattern.test(location)) {
            fail(form.location, "Use 2 to 80 letters, numbers, spaces or simple punctuation.");
        } else {
            setError(form.location, "");
            values.location = location;
        }

        const area = numberValue(form.farm_area);
        if (area === null) {
            fail(form.farm_area, "Enter the farm area.");
        } else if (!Number.isFinite(area) || area <= 0 || area > 5000) {
            fail(form.farm_area, "Enter an area greater than 0 and up to 5000 acres.");
        } else {
            setError(form.farm_area, "");
            values.farm_area_acres = Math.round(area * 100) / 100;
        }

        if (!SEASONS.includes(form.season.value)) {
            fail(form.season, "Select a season.");
        } else {
            setError(form.season, "");
            values.season = form.season.value;
        }

        if (!SOILS.includes(form.soil_type.value)) {
            fail(form.soil_type, "Select a soil type.");
        } else {
            setError(form.soil_type, "");
            values.soil_type = form.soil_type.value;
        }

        const ph = numberValue(form.soil_ph);
        if (ph === null) {
            fail(form.soil_ph, "Enter the soil pH.");
        } else if (!Number.isFinite(ph) || ph < 3.5 || ph > 10) {
            fail(form.soil_ph, "Enter a pH from 3.5 to 10.");
        } else {
            setError(form.soil_ph, "");
            values.soil_ph = Math.round(ph * 100) / 100;
        }

        const nutrientRules = [
            ["nitrogen", "nitrogen_kg_per_ha", 1000, "Nitrogen"],
            ["phosphorus", "phosphorus_kg_per_ha", 500, "Phosphorus"],
            ["potassium", "potassium_kg_per_ha", 1000, "Potassium"]
        ];
        nutrientRules.forEach(function (rule) {
            const input = form.elements[rule[0]];
            const amount = numberValue(input);
            if (amount === null) {
                fail(input, "Enter " + rule[3].toLowerCase() + ".");
            } else if (!Number.isFinite(amount) || amount < 0 || amount > rule[2]) {
                fail(input, rule[3] + " must be from 0 to " + rule[2] + " kg/ha.");
            } else {
                setError(input, "");
                values[rule[1]] = Math.round(amount * 100) / 100;
            }
        });

        if (!WATER.includes(form.water_availability.value)) {
            fail(form.water_availability, "Select water availability.");
        } else {
            setError(form.water_availability, "");
            values.water_availability = form.water_availability.value;
        }

        const budget = numberValue(form.budget);
        if (budget === null) {
            fail(form.budget, "Enter the budget.");
        } else if (!Number.isFinite(budget) || budget <= 0 || budget > 100000000) {
            fail(form.budget, "Enter a budget greater than 0 and up to 10 crore INR.");
        } else {
            setError(form.budget, "");
            values.budget_inr = Math.round(budget * 100) / 100;
        }

        return valid ? values : null;
    }

    function downloadRecord(record) {
        const blob = new Blob([JSON.stringify(record, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "farmer-input.json";
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
    }

    document.addEventListener("DOMContentLoaded", function () {
        const form = document.getElementById("farm-form");
        const banner = document.getElementById("save-banner");
        const download = document.getElementById("download-record");
        let latest = null;

        form.addEventListener("submit", function (event) {
            event.preventDefault();
            const record = validate(form);
            banner.classList.remove("show");
            if (!record) {
                const firstInvalid = form.querySelector(".is-invalid input, .is-invalid select");
                if (firstInvalid) {
                    firstInvalid.focus();
                }
                return;
            }
            latest = record;
            localStorage.setItem(STORAGE_KEY, JSON.stringify(record));
            banner.classList.add("show");
            banner.scrollIntoView({ block: "nearest" });
        });

        form.addEventListener("reset", function () {
            window.setTimeout(function () {
                clearErrors(form);
                banner.classList.remove("show");
                latest = null;
            }, 0);
        });

        download.addEventListener("click", function () {
            const stored = latest || JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
            if (stored) {
                downloadRecord(stored);
            }
        });
    });
})();
