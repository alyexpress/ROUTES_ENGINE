const loader = document.querySelector("span.loader")
const fsRequire = document.querySelector("span.fullscreen-require")
const routeUrl = document.getElementById("routeUrl")
const table = document.querySelector("table > tbody")
let data;


document.addEventListener('DOMContentLoaded', async () => {
    data = await fetch('data/data.json').then(response => response.json())
        .catch(Error => window.location.href = "start.html"); routeUrl.href = data["url"]
    for (let i = 0; i < data["points"].length; i++) {
        let tr = document.createElement("tr")
        tr.innerHTML = '<td>'+ data["points"][i]["id"] +'</td>' +
            '<td>'+ data["points"][i]["type"] +'</td>' +
            '<td>'+ data["points"][i]["address"] +'</td>' +
            '<td>'+ data["points"][i]["boxes"] +'</td>'
        table.appendChild(tr)
    }
});

window.onload = function() {
    if (window.innerWidth < 1700 || window.innerHeight < 750)
        fsRequire.classList.remove("d-none")
    loader.classList.add("loading")
    setTimeout(function() { loader.remove() },300);
}

window.onresize = function () {
    if (fsRequire.classList.contains("d-none")) {
        if (window.innerWidth < 1700 || window.innerHeight < 750)
            fsRequire.classList.remove("d-none")
    } else {
        if (window.innerWidth >= 1700 && window.innerHeight >= 750)
            fsRequire.classList.add("d-none")
    }
}