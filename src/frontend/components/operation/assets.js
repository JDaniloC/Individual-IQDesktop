function sanitizeAsset(asset) {
    return asset.replace("/", "").replace(" (OTC)", "-OTC")
}

function searchAsset(asset, type, catalogador = false) {
    function changeSelected(image, title) {
        if (catalogador) {
            document.querySelector(".catalogador img").src = image;
            return
        }
        let selected = document.querySelector("div.asset");
        selected.querySelector("img").src = image;
        selected.querySelector("h3").textContent = title;
        selected.querySelector("p").textContent = type;
    }

    if (asset.indexOf("-OTC") !== -1) {
        for (let index = 0; index < otcOptions.length; index++) {
            const element = otcOptions[index];
            const title = sanitizeAsset(element['title']);
            if (title == asset) {
                changeSelected(element['image'], element['title'])
                index = otcOptions.length;
            }
        }
    } else {
        var found = false;
        for (let index = 0; index < binaryOptions.length; index++) {
            const element = binaryOptions[index];
            const title = sanitizeAsset(element['title']);
            if (title == asset) {
                changeSelected(element['image'], 
                    element['title'], 'Binária')
                index = binaryOptions.length;
                found = true;
            }
        }
        if (found) { return }
        for (let index = 0; index < digitalOptions.length; index++) {
            const element = digitalOptions[index];
            const title = element['title'].replace("/", "").replace(" (OTC)", "-OTC");
            if (title == asset) {
                changeSelected(element['image'], 
                    element['title'], 'Digital e binária')
                index = digitalOptions.length;
            }
        }
    }
}