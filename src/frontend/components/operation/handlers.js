var secondsToWait = 0;
wait_time = setInterval(() => {
    if (secondsToWait > 0) {
        secondsToWait -= 1;
    }
    const minutes = secondsToWait >= 60 ? Math.round(secondsToWait / 60) : 0;
    const seconds = secondsToWait % 60;
    document.querySelector(
        "#schedule p"
    ).innerText = `${padHour(minutes, 2)}:${padHour(seconds, 2)}`
}, 1000);
function padHour(num, size) {
    num = num.toString();
    while (num.length < size) num = "0" + num;
    return num;
}
connector.expose(displayTime)
function displayTime(seconds) {
    secondsToWait = seconds;
}

// Functions to logs, news, history and stops
connector.expose(addNews)
function addNews(horario, paridade, impacto, texto) {
    const li = document.createElement("li");
    li.innerText = `
    ${horario} | ${paridade} ${texto} ${impacto}
    `
    document.querySelector(".operation ul.news").appendChild(li);
}
connector.expose(addLog)
function addLog(date, hour, message) {
    let logs = document.querySelector(".operation ul.logs");
    let newLog = document.createElement("li");
    newLog.innerHTML = `
    <div>
        <p> ${date} </p> <p> ${hour} </p>
    </div> <p> ${message} </p>`
    logs.appendChild(newLog);

    logs.scrollBy(0, 200);
}

connector.expose(addHistory)
function addHistory(date, asset, amount, dir, type, result, color, live = true) {
    const localHistory = JSON.parse(localStorage.getItem("history"));
    localHistory.push({date, asset, amount, dir, type, result, color})
    localStorage.setItem("history", JSON.stringify(localHistory));

    let div = document.createElement("li");
    let [hour, day] = date.split("|");
    dir = (dir == "CALL") ? "up" : "down"
    
    div.innerHTML = `
    <span class="time">
        <p> ${hour} </p>
        <p> ${day} </p>
    </span>
    <span class="asset">
        <p> ${asset} </p>
        <p> ${type} </p>
    </span>
    <span class="result">
        <p class = "${color}"> ${result} </p>
        <p> $${amount} <img src="./images/${dir}.png"> </p>
    </span>`
    let history = document.querySelector("aside#history ul")
    history.appendChild(div);

    history.scrollBy(0, -200);

    if (live) {
        let span = document.querySelector("#commands span#direction")
        span.className = `no-dir`
        span.querySelector("img").src = `images/search.svg`;
    }
}
function loadHistory() {
    const localHistory = JSON.parse(localStorage.getItem("history"));
    if (localHistory === null) {
        localStorage.setItem("history", "[]");
    } else {
        localHistory.forEach(item => {
            addHistory(item.date, item.asset, item.amount, 
                       item.dir, item.type, item.result, 
                       item.color, false);
        });
    }
    localStorage.setItem("history", JSON.stringify([]));
}
function cleanHistory() {
    document.querySelector("aside#history ul").innerHTML = ""
    localStorage.setItem("history", "[]");
}
function verifyList() {
    const text = document.querySelector("#lista_sinais").value;
    connector.verify_list(text);
}
connector.expose(showListVerified)
function showListVerified(list) {
    const verifiedComponent = document.querySelector("ul#verified")
    verifiedComponent.innerHTML = ""
    for (const line of list) {
        verifiedComponent.innerHTML += `
        <li> ${line} </li>
        `
    }
}
connector.expose(addToListArea)
function addToListArea(text) {
    document.querySelector("#lista_sinais").value = text;
}

connector.expose(addCandles)
function addCandles(candles, _chart = "") {
    const tradeMap = document.querySelector(_chart + ".chart");
    let assets = tradeMap.firstElementChild;
    tradeMap.innerHTML = "";
    tradeMap.appendChild(assets);
    tradeMap.style.transform = "";
    let local = 0;
    let menor = 0;
    let maior = 0;
    candles.forEach(candle => {
        local -= candle['volume']
        if (local > maior) {
            maior = local;
        } else if (local < menor) {
            menor = local;
        }
    })

    const footer = document.createElement("footer");
    let length = maior - menor;
    local = 0;
    candles.forEach(candle => {
        let realLength = candle['volume'] * 10 / length;
        const span = document.createElement("span");
        span.className = candle['dir']
        span.style.height = `${Math.abs(realLength)}em`
        local -= realLength / 2
        span.style.transform = `translateY(${local}em)`
        local -= realLength / 2
        tradeMap.appendChild(span);
        
        const p = document.createElement("p");
        p.innerText = candle["from"];
        footer.appendChild(p);

        if (_chart !== "") {
            const hour = document.createElement("div");
            hour.innerText = candle['from'];
            span.appendChild(hour);
        }
    })

    tradeMap.appendChild(footer)
}
connector.expose(addChartToken)
function addChartToken(token, candles, _chart = "") {
    const velas = document.querySelectorAll(_chart + ".chart span");
    const hours = document.querySelectorAll(_chart + ".chart footer p");

    for (let i = 0; i < candles.length; i++) {
        const hour = candles[i];
        for (let j = 0; j < hours.length; j++) {
            const element = hours[j];
            if (element.innerText === hour) {
                velas[j].classList.add(token)
            }
        }
    }
}