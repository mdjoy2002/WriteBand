(() => {
    const storageKey = "writeband-theme";
    const root = document.documentElement;

    try {
        if (localStorage.getItem(storageKey) === "dark") {
            root.dataset.theme = "dark";
        }
    } catch (error) {
        // The theme still works for this page when browser storage is unavailable.
    }

    document.addEventListener("DOMContentLoaded", () => {
        const toggle = document.querySelector(".theme-toggle");

        if (!toggle) {
            return;
        }

        const icon = toggle.querySelector(".theme-toggle-icon");
        const label = toggle.querySelector(".sr-only");

        const updateToggle = () => {
            const isDark = root.dataset.theme === "dark";
            toggle.setAttribute("aria-pressed", String(isDark));
            toggle.setAttribute(
                "aria-label",
                isDark ? "Switch to light mode" : "Switch to dark mode",
            );
            icon.textContent = isDark ? "☀" : "☾";
            label.textContent = isDark ? "Enable light mode" : "Enable dark mode";
        };

        toggle.addEventListener("click", () => {
            const isDark = root.dataset.theme !== "dark";

            if (isDark) {
                root.dataset.theme = "dark";
            } else {
                delete root.dataset.theme;
            }

            try {
                localStorage.setItem(storageKey, isDark ? "dark" : "light");
            } catch (error) {
                // Theme selection remains active until this page is closed.
            }

            updateToggle();
        });

        updateToggle();
    });
})();
