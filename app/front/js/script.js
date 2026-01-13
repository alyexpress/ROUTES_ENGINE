const loader = document.querySelector("span.loader")
const fsRequire = document.querySelector("span.fullscreen-require")
const sidebar = document.querySelector(".sidebar .points")
const routeUrl = document.getElementById("routeUrl")
let data;

// Point block's elements
const PCoord1 = document.getElementById("coord1")
const PCoord2 = document.getElementById("coord2")
const PId = document.getElementById("id")
const PAddress = document.getElementById("address")
const PType = document.getElementById("type")
const PBoxes = document.getElementById("boxes")
const PIndex = document.getElementById("index")
const PImage = document.querySelector(".point-block > img")
const PUrl = document.querySelector("footer > a")


document.addEventListener('DOMContentLoaded', async () => {
    data = await fetch('data/data.json').then(response => response.json())
        .catch(Error => window.location.href = "start.html"); routeUrl.href = data["url"]
    for (let i = 0; i < data["points"].length; i++) {
        let label = document.createElement("label")
        label.innerHTML = '<input type="radio" name="point" value="'+ i +'" hidden>'+ data["points"][i]["address"]
        label.querySelector("input").addEventListener("change", RadioChange);
        sidebar.appendChild(label)
    }
    document.querySelector('input[name="point"]').checked = true
    RadioChange();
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

function RadioChange() {
    let i = document.querySelector('input[name="point"]:checked').value
    let point = data["points"][i]
    PIndex.innerText = point["id"]
    PImage.src = "../imgs/" + point["address"] + ".png"
    PCoord1.innerText = point["coords"][0]
    PCoord2.innerText = point["coords"][1]
    PId.innerText = point["id"]
    PAddress.innerText = point["address"]
    PType.innerText = point["type"]
    PBoxes.innerText = point["boxes"]
    PUrl.href = point["url"]
}

function RadioPlus() {
    let num = parseInt(PIndex.innerText)
    if (num < data["points"].length) {
        PIndex.innerText = (num + 1).toString()
        document.querySelectorAll('input[name="point"]')[num].checked = true
        RadioChange()
    }
}

function RadioMinus() {
    let num = parseInt(PIndex.innerText)
    if (num > 1) {
        PIndex.innerText = (num - 1).toString()
        document.querySelectorAll('input[name="point"]')[num - 2].checked = true
        RadioChange()
    }
}