// ================== FAUNARA FRONTEND SCRIPT ==================

// --------- Helpers ---------
function getMode() {
  const params = new URLSearchParams(window.location.search);
  return params.get("mode") || "image";
}

function showSection(mode) {
  document.getElementById("image-mode").style.display =
    mode === "image" ? "block" : "none";
  document.getElementById("feature-mode").style.display =
    mode === "feature" ? "block" : "none";
  document.getElementById("improve-mode").style.display =
    mode === "improve" ? "block" : "none";
}

function setInstruction(text) {
  document.getElementById("instruction-bar").textContent = text;
}

function resetResults() {
  document.getElementById("classification-result").innerHTML = "";
  document.getElementById("feature-result").innerHTML = "";
  document.getElementById("improve-result").innerHTML = "";
}

// ================== IMAGE CLASSIFICATION ==================
let selectedFile = null;
let capturedBlob = null;
let camStream = null;

function enableImageClassifier() {
  setInstruction(
    "Upload or capture an image of an animal and click Submit."
  );

  const uploadBtn = document.getElementById("img-upload-btn");
  const captureBtn = document.getElementById("img-capture-btn");
  const fileInput = document.getElementById("img-upload");
  const preview = document.getElementById("img-preview");
  const submitBtn = document.getElementById("img-submit-btn");
  const video = document.getElementById("camera-stream");
  const canvas = document.getElementById("camera-canvas");

  uploadBtn.onclick = () => fileInput.click();

  fileInput.onchange = (e) => {
    selectedFile = e.target.files[0];
    capturedBlob = null;
    if (selectedFile) {
      preview.innerHTML = `<img src="${URL.createObjectURL(
        selectedFile
      )}" style="max-width:200px;">`;
    }
  };

  captureBtn.onclick = async () => {
    try {
      camStream = await navigator.mediaDevices.getUserMedia({ video: true });
      video.srcObject = camStream;
      video.style.display = "block";
      preview.innerHTML = "";

      video.onclick = () => {
        canvas
          .getContext("2d")
          .drawImage(video, 0, 0, canvas.width, canvas.height);
        canvas.toBlob((blob) => {
          capturedBlob = blob;
          selectedFile = null;
        }, "image/jpeg");
        camStream.getTracks().forEach((t) => t.stop());
        video.style.display = "none";
        preview.innerHTML = "<i>Image captured</i>";
      };
    } catch {
      alert("Camera access failed. Use upload instead.");
    }
  };

  submitBtn.onclick = async () => {
    resetResults();

    let fileToSend = selectedFile;
    if (capturedBlob) {
      fileToSend = new File([capturedBlob], "captured.jpg", {
        type: "image/jpeg",
      });
    }

    if (!fileToSend) {
      setInstruction("Please upload or capture an image.");
      return;
    }

    setInstruction("Classifying, please wait...");

    const fd = new FormData();
    fd.append("image", fileToSend);

    try {
      const res = await fetch("/api/classify_image", {
        method: "POST",
        body: fd,
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || "Classification failed");
      }

      document.getElementById("popup-image").src =
        URL.createObjectURL(fileToSend);
      document.getElementById("popup-name").textContent = data.name;
      document.getElementById("popup-habitat").textContent =
        data.habitat || "Unknown";
      document.getElementById("popup-facts").textContent =
        data.facts || "No facts available";

      document.getElementById("result-popup").style.display = "flex";
    } catch (err) {
      document.getElementById(
        "classification-result"
      ).innerHTML = `<span style="color:red;">Error contacting backend</span>`;
      setInstruction("Backend error. Try again.");
    }
  };
}

// ================== FEATURE CLASSIFICATION ==================
function enableFeatureClassifier() {
  setInstruction("Enter all animal attributes and submit.");

  const form = document.getElementById("feature-form");

  form.onsubmit = async (e) => {
    e.preventDefault();
    resetResults();

    const formData = new FormData(form);
    const attributes = {};

    formData.forEach((value, key) => {
      attributes[key] = Number(value);
    });

    try {
      const res = await fetch("/api/classify_attributes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ attributes }),
      });

      const data = await res.json();
      if (!res.ok) throw new Error(data.error);

      document.getElementById("feature-result").innerHTML =
        `<b>Predicted Animal Class:</b> ${data.name}`;

      setInstruction("Classification successful!");
    } catch {
      document.getElementById("feature-result").innerHTML =
        `<span style="color:red;">Backend error</span>`;
    }
  };
}


// ================== IMPROVE MODE ==================
function enableImproveMode() {
  setInstruction("Add a new animal to improve FAUNARA.");

  const form = document.getElementById("improve-form");
  const imgInput = document.getElementById("improve-img-inp");
  const preview = document.getElementById("improve-img-preview");

  imgInput.onchange = () => {
    if (imgInput.files[0]) {
      preview.innerHTML = `<img src="${URL.createObjectURL(
        imgInput.files[0]
      )}" style="max-width:150px;">`;
    }
  };

  form.onsubmit = async (e) => {
    e.preventDefault();
    resetResults();

    const fd = new FormData(form);

    try {
      const res = await fetch("/api/animals", {
        method: "POST",
        body: fd,
      });

      const data = await res.json();

      if (!res.ok) throw new Error(data.error);

      document.getElementById(
        "improve-result"
      ).innerHTML = "<b>Animal added successfully!</b>";
      setInstruction("Thank you for improving FAUNARA!");
      form.reset();
      preview.innerHTML = "";
    } catch {
      document.getElementById(
        "improve-result"
      ).innerHTML = `<span style="color:red;">Error contacting backend</span>`;
    }
  };
}

// ================== INIT ==================
window.onload = () => {
  const mode = getMode();
  showSection(mode);
  resetResults();

  if (mode === "image") enableImageClassifier();
  if (mode === "feature") enableFeatureClassifier();
  if (mode === "improve") enableImproveMode();

  const exitBtn = document.getElementById("popup-exit-btn");
  if (exitBtn) {
    exitBtn.onclick = () => {
      document.getElementById("result-popup").style.display = "none";
      window.location.href = "/";
    };
  }
};
