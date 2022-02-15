function decreaseTimeframe() {
    let input = document.querySelector("#timeframe input");
    let hours = document.querySelector("#hour");
    let value = parseInt(input.value);
    if (value == 15) {
        input.value = 5;
        hours.value = 2
        hours.min = 2
    } else if (value == 5) {
        input.value = 1;
        hours.value = 1;
        hours.min = 1;
    }
}

function increaseTimeframe() {
    let input = document.querySelector("#timeframe input");
    let hours = document.querySelector("#hour");
    let value = parseInt(input.value);
    if (value == 1) {
        input.value = 5;
        hours.value = 2;
        hours.min = 2;
    } else if (value == 5) {
        input.value = 15;
        hours.value = 12;
        hours.min = 12;
    }
}

function stepUp(button) {
    button.parentNode.parentNode.querySelector('input').stepUp()
}
function stepDown(button) {
    button.parentNode.parentNode.querySelector('input').stepDown()
}
function enableCheck(button) {
    const input = button.previousElementSibling;
    const checked = input.checked;
    if (!checked && !input.disabled) {
        input.checked = !checked;
    }
}