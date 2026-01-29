const loader = document.querySelector("span.loader")
const fsRequire = document.querySelector("span.fullscreen-require")
const longLoader = document.querySelector("span.long-loader")
const dropFile = document.querySelector("input[type=file]")
const lastRoute = document.getElementById("lastRoute")


document.addEventListener('DOMContentLoaded', async () => {
    if (!await eel.lastRoute()()) lastRoute.classList.add("d-none")
})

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

dropFile.onchange = async function () {
    longLoader.classList.remove("d-none")
    const file = dropFile.files[0]
    let count = document.querySelector("input[type=number]").value
    const reader = new FileReader()
    reader.onload = async function (e) {
        const content = e.target.result
        let response = await eel.chooseFile(file.name, content, count)()
        if (response) window.location.href = "index.html"
    }
    reader.readAsDataURL(file)
}

// async function chooseFile() {
//     console.log(eel.chooseFile())
//     longLoader.classList.remove("d-none")
// }