// ------------------- Load States -------------------
async function loadStates() {
  const resp = await fetch("/get_states");
  const data = await resp.json();
  const stateSel = document.getElementById("stateSelect");
  stateSel.innerHTML = "<option value=''>Select State</option>";
  data.states.forEach(s => {
    let opt = document.createElement("option");
    opt.value = s;
    opt.textContent = s;
    stateSel.appendChild(opt);
  });
}

// ------------------- District Load -------------------
document.getElementById("stateSelect").addEventListener("change", async (e) => {
  const state = e.target.value;
  const distSel = document.getElementById("districtSelect");
  distSel.innerHTML = "<option value=''>Select District</option>";
  const courtSel = document.getElementById("courtComplexSelect");
  courtSel.innerHTML = "<option value=''>Select Court</option>";
  if (!state) return;

  const resp = await fetch(`/get_districts?state=${state}`);
  const data = await resp.json();
  data.districts.forEach(d => {
    let opt = document.createElement("option");
    opt.value = d;
    opt.textContent = d;
    distSel.appendChild(opt);
  });
});

// ------------------- Court Load -------------------
document.getElementById("districtSelect").addEventListener("change", async (e) => {
  const state = document.getElementById("stateSelect").value;
  const district = e.target.value;
  const courtSel = document.getElementById("courtComplexSelect");
  courtSel.innerHTML = "<option value=''>Select Court</option>";
  if (!district) return;

  const resp = await fetch(`/get_courts?state=${state}&district=${district}`);
  const data = await resp.json();
  data.courts.forEach(c => {
    let opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    courtSel.appendChild(opt);
  });
});

// ------------------- Captcha Load -------------------
async function loadCaptcha() {
  const captchaImg = document.getElementById("captchaImg");
  captchaImg.src = "/get_captcha?" + new Date().getTime();
}

// Load captcha on page load
loadCaptcha();

// Refresh captcha on click
document.getElementById("captchaImg").addEventListener("click", loadCaptcha);

// ------------------- Form Submission -------------------
document.getElementById("caseForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  const resultPre = document.getElementById("resultPre");
  resultPre.textContent = "Fetching case details...";

  try {
    const resp = await fetch("/query_case", {
      method: "POST",
      body: form
    });

    const json = await resp.json();

    if (resp.status !== 200) {
      resultPre.textContent = "❌ " + (json.error || "Unknown error");
      if (json.captcha_wrong) loadCaptcha(); // reload captcha if wrong
      return;
    }

    // Display case details
    let output = `✅ ${json.message}\n\nCase Details:\n`;
    output += JSON.stringify(json.case_info, null, 2) + "\n\n";
    output += "Acts/Sections:\n" + json.acts.join(", ") + "\n\n";
    output += "Orders:\n";
    json.orders.forEach(o => output += `${o.date}: ${o.description}\n`);
    output += "\nHearing / Process History:\n";
    json.process_history.forEach(p => output += `${p.date}: ${p.status}\n`);
    resultPre.textContent = output;

    // ------------------- Add Download Button -------------------
    let downloadBtn = document.getElementById("downloadBtn");
    if (downloadBtn) downloadBtn.remove(); // remove old button

    downloadBtn = document.createElement("button");
    downloadBtn.id = "downloadBtn";
    downloadBtn.textContent = "Download Case JSON";
    downloadBtn.style.marginTop = "10px";
    downloadBtn.onclick = () => {
      const blob = new Blob([JSON.stringify(json, null, 2)], {type: "application/json"});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${json.case_info["Case Number"]}_${json.case_info.State}.json`;
      a.click();
      URL.revokeObjectURL(url);
    };
    resultPre.parentNode.insertBefore(downloadBtn, resultPre.nextSibling);

  } catch (err) {
    console.error(err);
    resultPre.textContent = "❌ Error fetching case. Please try again.";
  }
});

// ------------------- Initialize -------------------
loadStates();
