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
function showHour(evt) {
    const textID = evt.target.id.replace("bar", "hour");
    const hour = document.getElementById(textID);
    hour.style.visibility = "visible";
}
function hideHour(evt) {
    const textID = evt.target.id.replace("bar", "hour");
    const hour = document.getElementById(textID);
    hour.style.visibility = "hidden";
}

connector.expose(addCandles)
function addCandles(candles) {
    const tradeMap = document.querySelector("svg.chart");
    const maxHeight = tradeMap.height.baseVal.value - 10;
    tradeMap.innerHTML = "";
    const minHeight = 5;
    const spacing = 10;

    let local = 0;
    let maior = 0;
    candles.forEach(candle => {
        tradeMap.setAttribute("data-max", candle['max']);
        tradeMap.setAttribute("data-min", candle['min']);
        tradeMap.setAttribute("data-close", candle['close']);
        local -= candle['volume']
        if (local > maior) {
            maior = local;
        }
    });

    let currentY = maior + 70;
    if (maxHeight < currentY + 10) {
        const diff = currentY - maxHeight;
        tradeMap.style.height = `calc(100% + ${diff}px)`;
    }
    const svgNS = tradeMap.namespaceURI;
    candles.forEach((candle, index) => {
        const height = Math.abs(Math.round(candle['volume']));
        const graph = document.createElementNS(svgNS, "g");
        const id = `-${candle['from']}`.replace(":", "");
        graph.classList.add(`${candle['dir']}`);
        graph.classList.add("bar");
        graph.onmouseover = showHour;
        graph.onmouseout = hideHour;
        
        const x = 40 * index + index * spacing;
        if (candle['dir'] == "call") {
            currentY -= height;
        }
        graph.innerHTML = `
        <rect width="40" height="${minHeight + height}" 
              id = "bar${id}" x="${x}" y="${currentY}">
        </rect>
        `
        if (candle['dir'] == "call") {
            currentY -= height;
        }
        currentY += height;
        tradeMap.appendChild(graph);
        
        const text = document.createElementNS(svgNS, "text");
        const textNode = document.createTextNode(candle["from"]);
        
        text.classList.add("text");
        text.id = "hour" + id;
        text.setAttribute("x", x);
        text.setAttribute("fill", "#FFF");
        text.setAttribute("y", maxHeight);

        text.appendChild(textNode);
        tradeMap.appendChild(text);
    })
}
connector.expose(addChartMark)
function addChartMark(token, hour) {
    switch (token) {
        case "win":
            token = "✅"
            break;
        case "lose":
            token = "❌"
            break;
        case "draw":
            token = "⚪️"
            break;
        case "gale":
            token = "🐔"
            break;
        default:
            token = "🔍"
            break;
    }
    
    const tradeMap = document.querySelector("svg.chart");
    const svgNS = tradeMap.namespaceURI;
    
    const id = `bar-${hour}`.replace(":", "");
    const box = document.getElementById(id).getBBox();
    const x = box.x + 8;
    const y = box.y - 10;
    
    const text = document.createElementNS(svgNS, "text");
    const textNode = document.createTextNode(token);
    text.setAttribute("x", x);
    text.setAttribute("y", y);
    text.setAttribute("fill", "#FFF");
    
    text.appendChild(textNode);
    tradeMap.appendChild(text);
}
connector.expose(addChartLine)
function addChartLine(value, color = "#177bbd") {
    const tradeMap = document.querySelector("svg.chart");
    const width = tradeMap.width.baseVal.value;
    const svgNS = tradeMap.namespaceURI;
    
    const max = parseFloat(tradeMap.getAttribute("data-max"));
    const min = parseFloat(tradeMap.getAttribute("data-min"));
    const close = parseFloat(tradeMap.getAttribute("data-close"));
    const normalized = (value - min) / (max - min)
    const volume = (close - normalized) * 400;

    if (value > close) {
        value = Math.abs(close - volume);
    } else {
        value = Math.abs(close + volume);
    }
    
    const line = document.createElementNS(svgNS, "line");
    line.classList.add("line");
    line.style.stroke = color;
    line.setAttribute("x1", 0);
    line.setAttribute("x2", width);
    line.setAttribute("y1", value);
    line.setAttribute("y2", value);
    
    tradeMap.appendChild(line);
}