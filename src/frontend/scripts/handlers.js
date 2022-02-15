connector.expose(updateInfos)
function updateInfos(data) {
    document.title = data.nome_bot;
    document.querySelector("header").innerHTML = `
        <img src="images/favicon.ico" alt="Bot icon">
        ${data.titulo}`;
    document.querySelector(
        ".btn.buy"
    ).setAttribute('href', data.license);
    document.querySelector(
        ".additionalConfig a"
    ).setAttribute('href', data.suporte1);
    document.querySelector(
        ".additionalConfig a + a"
    ).setAttribute('href', data.suporte2);

    localStorage.setItem("infos", JSON.stringify(data))
}

connector.expose(animatePopUp)
function animatePopUp(img, text, dir = "") {
    const overlay = document.querySelector(".overlay");
    overlay.innerHTML = `
    <div>
        <img src="images/${img}" alt="msg alert">
        <p style = "text-align: center;"> ${text} </p>
    </div>
    `;
    overlay.id = "animated";

    if (dir != "") {
        notify(text, './audios/trade.mp3')

        let span = document.querySelector("#commands span#direction")
        span.className = `${dir}-dir`
        span.querySelector("img").src = `images/${dir}.png`;
    } else {
        if (img === "win.svg") {
            notify(text, './audios/win.mp3')
        } else if (img === "loose.svg") {
            notify(text, './audios/loss.mp3')
        }
    }
}
function removePopUp() {
    const overlay = document.querySelector(".overlay");
    overlay.innerHTML = "";
    overlay.removeAttribute("id");
}
