connector.expose(changeStops)
function changeStops(start, now, stopwin, stoploss, gain, loss) {
    if (document.querySelector(".profile .amount") == null) {
        return;
    }
    document.querySelector(".profile .amount").innerText = `$ ${now}`;
    document.querySelector(".profile .start").innerText = `$${start}`;
    document.querySelector(".profile #stoploss").innerText = `$${stoploss}`;
    document.querySelector(".profile #stopwin").innerText = `$${stopwin}`;
    document.querySelector(".profile #current").innerText = `$${gain}`;
    
    const win_prct = (gain > 0) ? Math.round(gain/stopwin * 100) : 0
    const loss_prct = (loss > 0) ? Math.round(loss/stoploss * 100): 0

    document.querySelector(
        ".profile .stops span div:last-child"
    ).style.backgroundImage = `linear-gradient(to right, var(--green-dark) ${win_prct}%, var(--bt-lighter) ${win_prct}%)`;

    document.querySelector(
        ".profile .stops span div:first-child"
    ).style.backgroundImage = `linear-gradient(to left, var(--red-dark) ${loss_prct}%, var(--bt-lighter) ${loss_prct}%)`;
}

function closeFullscreen() {
    try {
        if (document.exitFullscreen) {
            document.exitFullscreen();
        } else if (document.webkitExitFullscreen) { /* Safari */
            document.webkitExitFullscreen();
        } else if (document.msExitFullscreen) { /* IE11 */
            document.msExitFullscreen();
        }
    } catch (e) {
        console.error(e)
    }
}

function closeProgram() {
    connector.close_bot();
    localStorage.removeItem("config");
    closeFullscreen();
    $("#close-modal").click()
    document.querySelector(
        "section#login").style.display = "flex";
    document.querySelector(
        "section#main").style.display = "none";
    window.close();
}