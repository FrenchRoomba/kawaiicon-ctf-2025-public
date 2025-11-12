document.addEventListener("DOMContentLoaded", function() {
    const searchInput = document.getElementById("search-box");
    const resultsContainer = document.getElementById("results-container");

    searchInput.addEventListener("input", function() {
        const query = searchInput.value;
        if (query.length > 0) {
            fetch(`/search-autocomplete?query=${encodeURIComponent(query)}`)
                .then(response => response.text())
                .then(html => {
                    resultsContainer.innerHTML = html;
                    resultsContainer.style.display = "block";
                })
        } else {
            resultsContainer.innerHTML = "";
            resultsContainer.style.display = "none";
        }
    });
});
