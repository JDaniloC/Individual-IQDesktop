function addFilter(lista, prev, select, type) {
    lista.forEach(option => {
        const element = document.createElement("span")
        const checked = prev.indexOf(
            option)  !== -1 ? "checked" : ""
        element.innerHTML = `
            <input name = "${type}Option"
                onchange = "selectFilter(this)"
                value = "${option}" ${checked}
                id = "${type}${option}" 
                type = "checkbox" hidden/>
            <label for = "${type}${option}">
                ${option}
            </label>
        `
        select.appendChild(element);
    });
}
function loadAssets() {
    const config = JSON.parse(localStorage.getItem('config')) || {};
    const assets = config.assets || [];

    const select = document.querySelector(".catalogador .paridades");
    select.innerHTML = "";

    const lista = [
        ...digitalOptions.map(asset => sanitizeAsset(asset.title)),
        ...binaryOptions.map(asset => sanitizeAsset(asset.title)),
        ...otcOptions.map(asset => sanitizeAsset(asset.title))
    ];

    addFilter(lista, assets, select, "asset");
}
function selectFilter(input) {
    const config = JSON.parse(localStorage.getItem('config'));
    
    const assets = config.assets || [];
    if (input.checked) {
        assets.push(sanitizeAsset(input.value));
        config.assets = assets;
    } else {
        config.assets = assets.filter((asset) => 
            asset !== sanitizeAsset(input.value)
        );
    }

    localStorage.setItem('config', JSON.stringify(config));
    connector.change_settings(config);
}
function controlFilters(input) {
    const config = JSON.parse(localStorage.getItem('config'));
    
    if (input.id === "allAssets") {
        config.assets = [
            ...digitalOptions.map(asset => sanitizeAsset(asset.title)),
            ...binaryOptions.map(asset => sanitizeAsset(asset.title)),
            ...otcOptions.map(asset => sanitizeAsset(asset.title))
        ];
    } else {
        config.assets = [];
    }
    
    input.checked = false;
    localStorage.setItem('config', JSON.stringify(config));
    loadAssets();
}
function changeCataloguerType(input) {
    let listDisplay = "none";
    let taxasDisplay = "flex";
    if (input.id === "listType") {
        [listDisplay, taxasDisplay] = [taxasDisplay, listDisplay];
    } 

    document.querySelectorAll(".forList").forEach((item) => {
        item.style.display = listDisplay;
    })
    document.querySelectorAll(".forTaxas").forEach((item) => {
        item.style.display = taxasDisplay;
    })
}

function catalog() {
    document.querySelector(".cat_logs").innerHTML = "";
    const config = JSON.parse(localStorage.getItem('config'));
    const assets = config.assets || [];

    const catTimeframe = parseInt(document.querySelector("#cat_timeframe").value);
    const catPercent = parseInt(document.querySelector("#cat_percent").value);
    const catCandles = parseInt(document.querySelector("#cat_candles").value);
    const catGales = parseInt(document.querySelector("#cat_gales").value);
    const catLimit = parseInt(document.querySelector("#cat_limit").value);
    const catDays = parseInt(document.querySelector("#cat_days").value);
    const catHits = parseInt(document.querySelector("#cat_hits").value);
    const catFrom = document.querySelector("#cat_from").value;
    const catTo = document.querySelector("#cat_to").value;

    if (document.querySelector("#taxasType").checked) {
        connector.catalogar_taxas(catTimeframe, catHits, catCandles, assets);
    } else {
        connector.catalogar(catTimeframe, catDays, catPercent, 
            catGales, catLimit, catFrom, catTo, assets);
    }
}

connector.expose(addToCatalog)
function addToCatalog(messages) {
    const logsContainer = document.querySelector(".cat_logs")
    if (typeof(messages) === "string") {
        logsContainer.innerHTML += `<p> ${messages} </p>`;
    } else {
        for (const line of messages) {
            logsContainer.innerHTML += `
            <li> ${line} </li>
            `
        }
    }
}

loadAssets(); 
