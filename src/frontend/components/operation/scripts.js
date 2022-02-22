function setDisplay(query, value) {
    document.querySelector(
        query
    ).style.display = value;
}
function removeAllActive() {
    document.querySelectorAll(
        ".operation li.nav-item a"
    ).forEach(li => {
        li.classList.remove("active");
    });
}
function showLogs() {
    removeAllActive();
    document.querySelector(
        ".operation a#logs"
    ).classList.add("active");

    setDisplay(".operation .chart", "none");
    setDisplay(".operation .lista", "none");
    setDisplay(".operation .logsnews", "flex");
    setDisplay(".operation .catalogador", "none");
}
function showChart() {
    removeAllActive();
    document.querySelector(
        ".operation a#chart"
    ).classList.add("active");

    setDisplay(".operation .catalogador", "none");
    setDisplay(".operation .logsnews", "none");
    setDisplay(".operation .lista", "none");
    setDisplay(".operation .chart", "flex");
}
function showCatalogador() {
    removeAllActive();
    document.querySelector(
        ".operation a#catalogador"
    ).classList.add("active");

    setDisplay(".operation .chart", "none");
    setDisplay(".operation .lista", "none");
    setDisplay(".operation .logsnews", "none");
    setDisplay(".operation .catalogador", "flex");
}
function showLista() {
    removeAllActive();
    document.querySelector(
        ".operation a#lista"
    ).classList.add("active");

    setDisplay(".operation .chart", "none");
    setDisplay(".operation .lista", "flex");
    setDisplay(".operation .logsnews", "none");
    setDisplay(".operation .catalogador", "none");
}
