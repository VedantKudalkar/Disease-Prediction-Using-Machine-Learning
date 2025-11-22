document.addEventListener("DOMContentLoaded", function () {
  const numInput = document.getElementById("num-symptoms");
  const generateBtn = document.getElementById("generate-symptoms");
  const symptomForm = document.getElementById("symptom-form");
  const symptomInputs = document.getElementById("symptom-inputs");
  const resultContainer = document.getElementById("result-container");
  const resultDisplay = document.getElementById("result");
  const startOverBtn = document.getElementById("start-over");
  const specialistSection = document.getElementById("specialist-section");
  const datalistId = "symptom-suggestions";

  // Create a single datalist element globally
  let datalist = document.getElementById(datalistId);
  if (!datalist) {
    datalist = document.createElement("datalist");
    datalist.id = datalistId;
    document.body.appendChild(datalist);
  }

  generateBtn.addEventListener("click", () => {
    const num = parseInt(numInput.value);
    if (!num || num < 1 || num > 10) {
      alert("Please enter a number between 1 and 10.");
      return;
    }

    symptomInputs.innerHTML = "";
    for (let i = 0; i < num; i++) {
      const input = document.createElement("input");
      input.type = "text";
      input.placeholder = `Symptom ${i + 1}`;
      input.className = "symptom-input";
      input.setAttribute("list", datalistId); // Attach datalist early
      symptomInputs.appendChild(input);
    }

    symptomForm.style.display = "block";
  });

  symptomForm.addEventListener("submit", function (e) {
    e.preventDefault();

    const symptoms = [...document.querySelectorAll(".symptom-input")]
      .map(input => input.value.trim().toLowerCase())
      .filter(val => val !== "");

    if (symptoms.length === 0) {
      alert("Please enter at least one symptom.");
      return;
    }

    fetch("/predict/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symptoms })
    })
      .then(res => res.json())
      .then(data => {
        console.log("Response from backend:", data);

        if (!data.results || !Array.isArray(data.results)) {
          console.error("Invalid response: 'results' is missing or not an array.");
          resultDisplay.innerHTML = "<p>Unexpected response from the server.</p>";
          return;
        }

        const results = data.results;

        if (results.length === 0) {
          resultDisplay.innerHTML = "<p>No disease matched your symptoms.</p>";
          return;
        }

        const hasMissingKeys = results.some(res =>
          !res.hasOwnProperty("disease") ||
          !res.hasOwnProperty("confidence") ||
          !res.hasOwnProperty("match") ||
          !res.hasOwnProperty("description")
        );

        if (hasMissingKeys) {
          console.error("One or more results are missing required fields.");
          resultDisplay.innerHTML = "<p>Error: Incomplete data received from server.</p>";
          return;
        }

        resultDisplay.innerHTML = results.map((res, i) => {
          const disease = res.disease || "Unknown";
          const confidence = res.confidence !== undefined ? `${res.confidence}%` : "N/A";
          const description = res.description || "Description not available";

          return `
          <div class="result-item">
            <h3><i class="fas fa-virus"></i> Disease ${i + 1}: <span class="predicted-disease">${disease}</span></h3>
            <p><i class="fas fa-percentage"></i> Probability: <strong>${confidence}</strong></p>
            <p><i class="fas fa-info-circle"></i> Description: ${description}</p>
            <hr class="result-divider" />
          </div>

          `;

        }).join("");


        resultContainer.style.display = "block";
        specialistSection.style.display = "block";
      })
      .catch(err => {
        console.error("Prediction error:", err);
        resultDisplay.innerHTML = "<p style='color:red;'>An error occurred while predicting the disease. Please try again.</p>";
      });
  });

  startOverBtn.addEventListener("click", () => {
    symptomForm.reset();
    symptomInputs.innerHTML = "";
    symptomForm.style.display = "none";
    resultContainer.style.display = "none";
    resultDisplay.innerHTML = "";
    specialistSection.style.display = "none";
    numInput.value = "";
  });

  // Auto-suggestion handler (shared datalist)
  document.addEventListener("input", function (e) {
    if (e.target.classList.contains("symptom-input")) {
      const query = e.target.value.trim();
      if (query.length < 2) return;

      fetch(`/suggest/?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(data => {
          datalist.innerHTML = data.map(symptom => `<option value="${symptom}">`).join("");
        })
        .catch(err => console.error("Suggestion fetch error:", err));
    }
  });

  // Specialist lookup button handler
  document.getElementById("find-specialist-btn").addEventListener("click", () => {
    const location = document.getElementById("location-input").value.trim();
    const firstDiseaseEl = document.querySelector(".result-item .predicted-disease");
    const outputDiv = document.getElementById("specialist-output");

    if (!firstDiseaseEl || !location) {
      alert("Enter a location and ensure a disease is predicted.");
      return;
    }

    const disease = firstDiseaseEl.textContent.trim();

    fetch("/get-specialist/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ location, disease })
    })
      .then(res => res.json())
      .then(data => {
        if (data.error) throw new Error(data.error);

        outputDiv.innerHTML = `
          <p><strong>Specialist:</strong> ${data.specialist}</p>
          <a href="${data.maps_link}" target="_blank">📍 View on Google Maps</a>
        `;
      })
      .catch(err => {
        console.error("Specialist fetch error:", err);
        outputDiv.innerHTML = `<p style="color:red;">Error fetching specialist info.</p>`;
      });
  });

  loadWhoUpdates();
});

// WHO Updates
function loadWhoUpdates() {
  fetch("/who-updates/")
    .then(res => res.json())
    .then(data => {
      const container = document.getElementById("who-updates");
      container.innerHTML = "";

      data.forEach(update => {
        const item = document.createElement("li");
        item.innerHTML = `
          <strong>${update.name}</strong><br>
          <img src="/static/images/${update.image}" alt="${update.name}" style="width:100px;"><br>
          ${update.description}<br>
          <a href="${update.link}" target="_blank">Learn More</a>
        `;
        container.appendChild(item);
      });
    })
    .catch(err => console.error("Error loading WHO updates:", err));
}


// Displaying logic( Use if needed))

 /*          
          const match = res.match !== undefined ? `${res.match}%` : "N/A";
          */

// <!-- <p><i class="fas fa-check-circle"></i> Match Score: <strong>${match}</strong></p> -->