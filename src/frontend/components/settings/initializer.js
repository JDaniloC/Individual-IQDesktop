function stepUp(button) {
    button.parentNode.parentNode.querySelector(
        'input[type=number]').stepUp()
}
function stepDown(button) {
    button.parentNode.parentNode.querySelector(
        'input[type=number]').stepDown()
}
function loadTable(settings) {  
    const header = document.querySelector(
        settings + "table thead tr");
    for (let i = 0; i < 8; i++) {
        let newNode = document.createElement("th");
        if (i == 0) {
            newNode.innerText = "Entrada";
        } else {
            newNode.innerText = `${i}° Gale`;
        }
        newNode.setAttribute("scope", "col")
        header.appendChild(newNode);
    }
    
    const body = document.querySelector(
        settings + "table tbody");
    for (let i = 1; i < 9; i++) {
        let newTr = document.createElement("tr");
        
        let newNode = document.createElement("th");
        newNode.innerText = `${i}° Ciclo`;
        newNode.setAttribute("scope", "row")
        newTr.appendChild(newNode);

        for (let j = 1; j < 9; j++) { 
            newTr.innerHTML += `
            <td>
                <input type="number" class="form-control" placeholder="R$">
            </td>
            `
        }

        body.appendChild(newTr);
    }
}
var popoverTriggerList = [].slice.call(
    document.querySelectorAll('[data-bs-toggle="popover"]'))
var popoverList = popoverTriggerList.map(
    function (popoverTriggerEl) {
    return new bootstrap.Popover(popoverTriggerEl, {
        trigger: 'focus'
    })
})
$(function () {
    $('.dropdown-toggle').dropdown();
}); 

// Avoid refreshing page on submit
document.querySelectorAll("form").forEach(
    (form) => form.onsubmit = () => false);
loadTable("#settings-ciclosgale ");
loadTable("#settings-ciclossoros ");
closeSettings()