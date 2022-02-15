function setAsset(evt) {
    let li;
    evt.path.forEach(path => {
        if (path.tagName === "LI") {
            li = path;
        }
    });
    let image = li.querySelector("img").src;
    let title = li.querySelector("h3").textContent;
    let option = li.querySelector("p").textContent;

    const selected = document.querySelector(".operations .asset");
    selected.querySelector("img").src = image;
    selected.querySelector("h3").textContent = title;
    selected.querySelector("p").textContent = option;
    // saveChanges()
}
function placeAsset(container, option, type) {
    const li = document.createElement('li');
    li.innerHTML = `
    <img src="${option.image}"/>
    <div>
        <h3>${option.title}</h3>
        <p>${type}</p>
    </div>
    `
    li.addEventListener('click', setAsset);
    container.appendChild(li);
}
function generateAssets(type = "normal") {
    const options = document.querySelectorAll(".option-chooser button");
    options.forEach(option => {
        option.style.backgroundColor = "";
    })
    
    const container = document.querySelector('.others');
    container.innerHTML = "";
    if (type !== "OTC") {
        digitalOptions.forEach(option => {
            placeAsset(container, option, "Digital")
        })
        options[0].classList.add("active");
        options[1].classList.remove("active");
        binaryOptions.forEach(option => {
            placeAsset(container, option, "Binária")
        })
    } else {
        otcOptions.forEach(option => {
            placeAsset(container, option, "Ativo OTC")
        })
        options[0].classList.remove("active");
        options[1].classList.add("active");
    }
}
function showOthers() {
    const selected = document.querySelector("header .asset-chooser");
    if (selected.style.display === "") {
        selected.style.display = "flex";
        generateAssets('normal')
    } else {
        selected.style.display = "";
    }
}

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