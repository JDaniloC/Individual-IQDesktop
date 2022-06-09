function saveChanges() {
    function getValue(query, default_value = "") {
        let result;
        try {
            result = document.querySelector(query).value;
        } catch {
            console.log("Error in", query);
            result = default_value;
        }
        return result;
    }
    const config = JSON.parse(localStorage.getItem('config') || "{}");
    const alerts = JSON.parse(localStorage.getItem('alerts') || "{}");

    config.paridade = document.querySelector("#paridade"
    ).innerText.replace("/", "").replace(" (OTC)", "-OTC")
    config.delay = parseInt(getValue("#delay", config.delay))
    config.toros = parseInt(getValue("#toros", config.toros))
    config.valor = parseFloat(getValue("#valor", config.valor))
    config.minimo = parseInt(getValue("#minimo", config.minimo))
    
    config.token = getValue("#token", config.token)
    config.chat_id = getValue("#chat_id", config.chat_id)
    config.tipo_par = getValue("#tipo_par", config.tipo_par)
    config.vez_gale = getValue("#vez_gale", config.vez_gale)
    config.tipo_stop = getValue("#tipo_stop", config.tipo_stop)
    config.tipo_gale = getValue("#tipo_gale", config.tipo_gale)
    config.tendencia = getValue("#tendencia", config.tendencia)
    config.tipo_conta = getValue("#tipo_conta", config.tipo_conta)
    config.tipo_soros = getValue("#tipo_soros", config.tipo_soros)
    config.metatrader = getValue("#metatrader", config.metatrader)
    config.taxas_vela = getValue("#taxas_vela", config.taxas_vela)
    config.tipo_martin = getValue("#tipo_martin", config.tipo_martin)
    config.lista_sinais = getValue("#lista_sinais", config.lista_sinais)

    config.vchart_candles = parseInt(getValue("#vchart_candles", config.vchart_candles))
    config.vchart_high = parseInt(getValue("#vchart_high", config.vchart_high))
    config.max_trades = parseInt(getValue("#max_trades", config.max_trades))
    config.vchart_low = parseInt(getValue("#vchart_low", config.vchart_low))
    config.vchart_pct = parseInt(getValue("#vchart_pct", config.vchart_pct))
    config.prestopwin = parseInt(getValue("#prestopwin", config.prestopwin))
    config.max_soros = parseInt(getValue("#max_soros", config.max_soros))
    config.correcao = parseInt(getValue("#correcao", config.correcao))
    config.max_gale = parseInt(getValue("#max_gale", config.max_gale))
    config.gale_pct = parseInt(getValue("#gale_pct", config.gale_pct))
    config.chinesa_1 = parseInt(getValue("#chinesa_1", config.chinesa_1))
    config.chinesa_2 = parseInt(getValue("#chinesa_2", config.chinesa_2))
    config.berman_ema = parseInt(getValue("#berman_ema", config.berman_ema))
    config.chinesa_mad = parseInt(getValue("#chinesa_mad", config.chinesa_mad))
    config.berman_bbands = parseInt(getValue("#berman_bbands", config.berman_bbands))
    config.stoploss = parseFloat(getValue("#settings #stoploss", config.stoploss))
    config.stopwin = parseFloat(getValue("#settings #stopwin", config.stopwin))
    config.noticias_pre = parseInt(getValue("#noticias_pre", config.noticias_pre))
    config.noticias_pos = parseInt(getValue("#noticias_pos", config.noticias_pos))
    config.timeframe = parseInt(getValue("#timeframe input", config.timeframe))
    config.periodo_tendencia = parseInt(getValue(
        "#periodo_tendencia", config.periodo_tendencia))

    try {
        config.ciclos_gale = getCiclos("#settings-ciclosgale ")
        config.ciclos_soros = getCiclos("#settings-ciclossoros ")
        config.flexible = document.querySelector("#flexible").checked
        config.tendencia = document.querySelector("#tendencia").checked
        config.prestoploss = document.querySelector("#prestoploss").checked
        config.stop_ciclos = document.querySelector("#stop_ciclos").checked
        config.porcentagem = document.querySelector(
            "#porcentagem").value === "true"

        document.querySelectorAll("[name=estrategia]").forEach((item) => {
            if (item.checked) {
                config.estrategia = item.value;
            }
        })

        alerts.notification = getValue('#notification', 
            alerts.notification) === "true" ? true : false
        alerts.notificationSound = document.querySelector(
            "#notificationSound").checked

        if (!document.querySelector("#delaye").checked) {
            config.delay = false;
        } 
    } catch (err) { console.error(err) }

    localStorage.setItem('config', JSON.stringify(config));
    localStorage.setItem('alerts', JSON.stringify(alerts));
    connector.change_settings(config);
    closeSettings()

    const accountType = document.querySelector(".profile-infos sub");
    if (accountType) {
        accountType.innerText = `Conta: ${getValue("#tipo_conta").toUpperCase()}`;
    }
}

function loadConfig() {
    function setValue(value, query) {
        document.querySelector(query).value = value;
    }
    let config = JSON.parse(localStorage.getItem('config'));
    let alerts = JSON.parse(localStorage.getItem('alerts'));
    if (config == null) {
        return
    }
    setValue(config.valor, "#valor")
    setValue(config.timeframe, "#timeframe input")
    if (!alerts.sound) {
        document.querySelector(
            ".additionalConfig i"
        ).innerHTML = "&#xf6a9;";
    }

    setValue(alerts.notification ? "true" : "false", "#notification")
    setValue(config.periodo_tendencia, "#periodo_tendencia")
    setValue(config.vchart_candles, "#vchart_candles")
    setValue(config.stoploss, "#settings #stoploss")
    setValue(config.berman_bbands, "#berman_bbands")
    setValue(config.noticias_pos, "#noticias_pos")
    setValue(config.noticias_pre, "#noticias_pre")
    setValue(config.stopwin, "#settings #stopwin")
    setValue(config.lista_sinais, "#lista_sinais")
    setValue(config.tipo_martin, "#tipo_martin")
    setValue(config.vchart_high, "#vchart_high")
    setValue(config.metatrader, "#metatrader")
    setValue(config.tipo_conta, "#tipo_conta")
    setValue(config.tipo_soros, "#tipo_soros")
    setValue(config.prestopwin, "#prestopwin")
    setValue(config.vchart_low, "#vchart_low")
    setValue(config.vchart_pct, "#vchart_pct")
    setValue(config.taxas_vela, "#taxas_vela")
    setValue(config.max_trades, "#max_trades")
    setValue(config.tipo_gale, "#tipo_gale")
    setValue(config.tipo_stop, "#tipo_stop")
    setValue(config.max_soros, "#max_soros")
    setValue(config.gale_pct, "#gale_pct")
    setValue(config.max_gale, "#max_gale")
    setValue(config.vez_gale, "#vez_gale")
    setValue(config.tipo_par, "#tipo_par")
    setValue(config.correcao, "#correcao")
    setValue(config.chat_id, "#chat_id")
    setValue(config.minimo, "#minimo")
    setValue(config.toros, "#toros")
    setValue(config.token, "#token")

    if (config['delay'] != false) {
        document.querySelector("#delaye").checked = true;
        setValue(config.delay, "#delay")
    }
    document.querySelector("#flexible").checked = config.flexible;
    document.querySelector("#tendencia").checked = config.tendencia;
    document.querySelector("#porcentagem").value = config.porcentagem;
    document.querySelector("#prestoploss").checked = config.prestoploss;
    document.querySelector("#stop_ciclos").checked = alerts.stop_ciclos;
    document.querySelector(
        "#notificationSound"
    ).checked = alerts.notificationSound;
    
    document.querySelectorAll("[name=estrategia]").forEach((item) => {
        if (item.value === config.estrategia) {
            item.checked = true;
        }
    })
    
    changeValueType();
    setCiclos("#settings-ciclosgale ", config.ciclos_gale) 
    setCiclos("#settings-ciclossoros ", config.ciclos_soros) 
}
