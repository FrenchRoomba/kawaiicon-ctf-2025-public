(function() {
    let unlock_btn = document.getElementById("unlock-btn");
    let video = document.getElementById('video');
    let canvas = document.getElementById('canvas');
    let backend = window.origin.replace(/\:\d+\/?/, '') + ":8000";

    window.addEventListener('load', async function() {
        let stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        video.srcObject = stream;
    })

    unlock.addEventListener('click', async function() {
        canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);

        let image_data = await new Promise((resolve, reject) => {
            canvas.toBlob(resolve, 'image/jpeg');
        })

        var formData = new FormData();
        formData.append('image', image_data);
        var response = await fetch(backend + "/unlock", {
            method: "POST",
            body: formData,
        })
        if (response.ok) {
            var result = await response.json();
            if (result.flag) {
                alert(`Your unlock code is ${result.flag}`)
            } else {
                alert(`You're not the captain! Similarity ${Math.floor(result.similarity * 100)}%, ${Math.floor(result.required * 100)}% required.`);
            }
        } else if (response.status == 503) {
            // HTTP overload code
            alert("Too busy right now, please wait a bit")
        }
    });
})()
