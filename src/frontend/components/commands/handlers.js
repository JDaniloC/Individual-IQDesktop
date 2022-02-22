var waitingTime;

function toggleTrade(input, fromSwitch = false) {
    if (input.checked) {
        saveChanges();
        const waitTime = document.querySelector("#trade-hour").value;
        if (!waitTime) {
            connector.start_trade()
            document.querySelector("#botIcon").classList.add("bright");
        } else {
            const [hour, minute] = waitTime.split(':');
            const future = new Date().setHours(hour, minute, 0, 0);
            const diff = new Date(future) - new Date() - 3000;
            if (diff > 0) {
                waitingTime = setTimeout(() => {
                    connector.start_trade()
                }, diff);
                addLog("[BOT]", "", `🤖 Esperando ${waitTime} para operar...`);
                document.querySelector("#botIcon").classList.add("bright");
            } else {
                addLog("[BOT]", "", `🤖 Coloque uma hora no futuro!`);
                input.checked = false;
            }
        }
    } else {
        clearTimeout(waitingTime);
        let span = document.querySelector("#commands span#direction")
        span.querySelector("img").src = `images/search.svg`;
        span.className = `no-dir`
        if (!fromSwitch)  {
            connector.stop_trade()
            input.disabled = true;
        }        
    }
}
connector.expose(switchOffTradeBtn)
function switchOffTradeBtn() {
    const input = document.querySelector("#start_trade");
    document.querySelector("#botIcon").classList.remove("bright");
    input.checked = false;
    toggleTrade(input);
    input.disabled = false;
}

connector.expose(changePayout)
function changePayout(payout = null, paridade = "", type = "") {
    let value = document.querySelector(
        "#commands #amount input"
    ).value;
    const porcento = document.querySelector(
        "#porcentagem").value === "true";
    if (porcento) {
        const balance = parseFloat(document.querySelector(
            ".amount").textContent.substring(2));
        value = balance * value / 100;
    }

    let span = document.querySelector("#commands span#payout");
    if (payout == null) {
        payout = parseFloat(span.querySelector("h1").innerText) / 100;
    }
    span.innerHTML = `
    <h6> Profit </h6>
    <div>
        <p>+</p>
        <h1> ${parseInt(payout * 100)} </h1>
        <p>%</p>
    </div>
    <p> +$${(value * payout).toFixed(2)} </p>
    `;
    if (paridade !== "") {
        searchAsset(paridade, type)
    }
}