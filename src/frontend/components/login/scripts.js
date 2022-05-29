function authenticateLicenseEveryDay(accountEmail) {
    setInterval(async () => {
        var licensed = false;
        var index = 0;
        while (!licensed && index < 2) {
            [licensed, _] = await connector.autenticar_licenca(accountEmail)()
            index += 1;
        }
        if (!licensed) {
            confirm("Verifique sua licença!!")
            window.close();
        }
    }, 1000 * 60 * 60 * 24)
}

async function login() {
    const email = document.querySelector(
        "#login input[type=email]")
    const password = document.querySelector(
        "#login input[type=password]")
    const button = document.querySelector(
        "#login button.access")
    button.disabled = true;
    const accountEmail = email.value;
    const [auth, msg] = await connector.login(
        accountEmail, password.value)();
    if (auth) {
        document.querySelector(
            "section#login").style.display = "none";
        document.querySelector(
            "section#main").style.display = "flex";
        localStorage.setItem("email", accountEmail);
        localStorage.setItem("senha", password.value);

        email.value = "";
        password.value = "";

        $("main .profile").load("./components/profile/index.html", () => {
            document.querySelector(
                ".profile-infos .license"
            ).innerText = msg;
        });
        $("aside#commands").load("./components/commands/index.html", () => {
            clickSoundAll();
            loadConfig();
            saveChanges();
        });
        
        loadHistory();
        authenticateLicenseEveryDay(accountEmail);
    } else {
        document.querySelector("#login p"
            ).innerText = msg
        email.style.borderColor = "red";
        password.style.borderColor = "red";
    }
    button.disabled = false;
}

function verifyLogin() {
    const alerts = localStorage.getItem("alerts");
    const email = localStorage.getItem("email");
    const senha = localStorage.getItem("senha");
    if (email && senha) {
        document.querySelector(
            "#login input[type=email]"
        ).value = email;
        document.querySelector(
            "#login input[type=password]"
        ).value = senha;
        login();
    }
    if (!alerts) {
        localStorage.setItem("alerts", JSON.stringify({
            "notificationSound": false,
            "notification": true,
            "sound": true
        }))
    }
}
