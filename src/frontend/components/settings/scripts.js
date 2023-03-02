function openSettings() {
    document.querySelector(".settings-container").style.display = "flex";
    document.querySelector(".blur").style.display = "block";
}
function closeSettings() {
    document.querySelector(".settings-container").style.display = "none";
    document.querySelector(".blur").style.display = "none";
}
function removeAllActiveSettings() {
    document.querySelectorAll(
        "#settings ul.nav a.nav-link"
    ).forEach(li => {
        li.classList.remove("active");
    });
}
function resetShowSettings() {
    setDisplay("#settings #settings-geral", "none");
    setDisplay("#settings #settings-filter", "none");
    setDisplay("#settings #settings-strategies", "none");
    setDisplay("#settings #settings-ciclosgale", "none");
    setDisplay("#settings #settings-ciclossoros", "none");
}
function showGeral() {
    removeAllActiveSettings()
    document.querySelector(
        "#settings a#geral"
    ).classList.add("active");

    resetShowSettings()
    setDisplay("#settings #settings-geral", "flex");
}
function showStrategies() {
    removeAllActiveSettings()
    document.querySelector(
        "#settings a#strategies"
    ).classList.add("active");

    resetShowSettings()
    setDisplay("#settings #settings-strategies", "flex");
}
function showFilters() {
    removeAllActiveSettings()
    document.querySelector(
        "#settings a#filter"
    ).classList.add("active");
    
    resetShowSettings()
    setDisplay("#settings #settings-filter", "flex");
}
function showCiclosGales() {
    removeAllActiveSettings()
    document.querySelector(
        "#settings a#gales"
    ).classList.add("active");

    resetShowSettings()
    setDisplay("#settings #settings-ciclosgale", "flex");
}
function showCiclosSoros() {
    removeAllActiveSettings()
    document.querySelector(
        "#settings a#soros"
    ).classList.add("active");

    resetShowSettings()
    setDisplay("#settings #settings-ciclossoros", "flex");
}
function getCiclos(table) {
    let result = [];
    const rows = document.querySelectorAll(table + "tr");
    for (let i = 1; i < rows.length; i++) {
        const columns = rows[i].querySelectorAll("input");
        result.push([]);
        for (let j = 0; j < columns.length; j ++) {
            if (columns[j].value !== "" && columns[j].value !== "0") {
                result[i - 1].push(parseFloat(columns[j].value))
            } else {
                if (j === 0) {
                    result.splice(i - 1, 1);
                }
                break;
            }
        }
        if (result.length < i) {
            break;
        }
    }
    return result;
}
function setCiclos(table, ciclos) {
    const rows = document.querySelectorAll(table + "tr");
    for (let i = 0; i < rows.length; i++) {
        if (i >= ciclos.length) {
            break;
        }
        const columns = rows[i + 1].querySelectorAll("input");
        for (let j = 0; j < columns.length; j ++) {
            if (j >= ciclos[i].length) {
                break;
            }
            columns[j].value = ciclos[i][j]
        }
    }
}

function changeValueType() {
    const percent = document.querySelector(
        "#porcentagem").value === "true";
    const value = document.querySelector("#valor").value
    const amountTxt = `<input type="number" onchange="changePayout(); 
        saveChanges()" value="${value}" min="2" max="2000" id="valor">`
    if (percent) {
        document.querySelector(".winmode1").style.display = "none";
        document.querySelector(".winmode2").style.display = "flex";
        document.querySelector(".lossmode1").style.display = "none";
        document.querySelector(".lossmode2").style.display = "flex";
        document.querySelector("#amount span").innerHTML = `${amountTxt}%`
    } else {
        document.querySelector(".winmode2").style.display = "none";
        document.querySelector(".winmode1").style.display = "flex";
        document.querySelector(".lossmode2").style.display = "none";
        document.querySelector(".lossmode1").style.display = "flex";
        document.querySelector("#amount span").innerHTML = `$${amountTxt}`
    }
    changePayout();
}