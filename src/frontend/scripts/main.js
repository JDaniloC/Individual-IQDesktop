function notify(text = "", audio = "") {
    let alerts = JSON.parse(localStorage.getItem("alerts"));
    
    if (alerts.notification && text !== "" &&
        Notification.permission === 'granted') {
        new Notification("BearBot | Lista", {
            body: text, icon: "images/favicon.ico",
            silent: !alerts.notificationSound
        })
    }
    if (alerts.sound && audio !== "") {
        new Audio(audio).play()
    }
}
function clickSoundAll() {
    document.querySelectorAll('button').forEach(element => {
        element.addEventListener('click', () => {
            notify("", "./audios/click.mp3")
        })
    });
    document.querySelectorAll('a').forEach(element => {
        element.addEventListener('click', () => {
            notify("", "./audios/click.mp3")
        })
    })
}
function toggleSound() {
    let alerts = JSON.parse(localStorage.getItem("alerts"));
    if (alerts.sound) {
        alerts.sound = false;
        document.querySelector(".additionalConfig i").innerHTML = "&#xf6a9;";
    } else {
        alerts.sound = true;
        document.querySelector(".additionalConfig i").innerHTML = "&#xf027;";
    }
    localStorage.setItem('alerts', JSON.stringify(alerts));
}
