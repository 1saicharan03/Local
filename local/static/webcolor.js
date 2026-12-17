// ================================
// ELEMENTS
// ================================

const applyBtn = document.getElementById("applyBtn");
const stateSelect = document.getElementById("state");
const citySelect = document.getElementById("city");
const locationText = document.getElementById("selectedLocation");

// Hidden inputs inside the navbar search form
const searchState = document.getElementById("searchState");
const searchCity = document.getElementById("searchCity");

// Keep the search form's hidden inputs in sync with the chosen location
function syncSearchLocation(state, city) {
    if (searchState) searchState.value = state || "";
    if (searchCity) searchCity.value = city || "";

    document.querySelectorAll(".category-pill").forEach(link => {
        const url = new URL(link.href, window.location.origin);
        if (state) url.searchParams.set("state", state);
        else url.searchParams.delete("state");
        if (city) url.searchParams.set("city", city);
        else url.searchParams.delete("city");
        link.href = url.toString();
    });

    const localityLink = document.getElementById("localityLink");
    if (localityLink) {
        const url = new URL(localityLink.href, window.location.origin);
        if (state) url.searchParams.set("state", state);
        else url.searchParams.delete("state");
        if (city) url.searchParams.set("city", city);
        else url.searchParams.delete("city");
        localityLink.href = url.toString();
    }
}

// ================================
// APPLY LOCATION
// ================================

applyBtn.addEventListener("click", function () {

    const state = stateSelect.value;
    const city = citySelect.value;

    if (
        state === "Select State" ||
        city === "Select City" ||
        stateSelect.selectedIndex === 0 ||
        citySelect.selectedIndex === 0
    ) {
        alert("Please select both State and City.");
        return;
    }

    // Enable Color Theme
    document.body.classList.add("color");

    // Update Navbar Location
    locationText.textContent = `${city}, ${state}`;

    // Save
    localStorage.setItem("selectedState", state);
    localStorage.setItem("selectedCity", city);
    localStorage.setItem("theme", "color");

    // Send location with the next search
    syncSearchLocation(state, city);

    // Close Dropdown
    const dropdownButton = document.querySelector(".location-btn");
    const dropdown =
        bootstrap.Dropdown.getOrCreateInstance(dropdownButton);

    dropdown.hide();

});

// ================================
// RESTORE SAVED DATA
// ================================

window.addEventListener("DOMContentLoaded", () => {

    const savedTheme = localStorage.getItem("theme");
    const savedState = localStorage.getItem("selectedState");
    const savedCity = localStorage.getItem("selectedCity");

    if (savedTheme === "color") {

        document.body.classList.add("color");

    }

    if (savedState && savedCity) {

        stateSelect.value = savedState;
        citySelect.value = savedCity;

        locationText.textContent =
            `${savedCity}, ${savedState}`;
        syncSearchLocation(savedState, savedCity);
    }

});

const clearBtn = document.getElementById("clearLocation");

clearBtn.addEventListener("click", () => {

    // Remove theme
    document.body.classList.remove("color");

    // Reset dropdowns
    stateSelect.selectedIndex = 0;
    citySelect.selectedIndex = 0;

    // Reset navbar text
    locationText.textContent = "Choose Location";

    // Remove saved data
    localStorage.removeItem("selectedState");
    localStorage.removeItem("selectedCity");
    localStorage.removeItem("theme");

     // Search everywhere again
    syncSearchLocation("", "");

    // Close dropdown
    const dropdownButton = document.querySelector(".location-btn");
    bootstrap.Dropdown.getOrCreateInstance(dropdownButton).hide();


});