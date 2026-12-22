document.addEventListener("DOMContentLoaded", () => {
  const menu = document.querySelector("#menu-toggle");
  if (menu) {
    const sidebar = document.querySelector(".sidebar");
    const backdrop = document.querySelector("#nav-backdrop");
    const setMenu = open => {
      sidebar.classList.toggle("open", open);
      backdrop.hidden = !open;
      menu.setAttribute("aria-expanded", String(open));
    };
    menu.addEventListener("click", () => setMenu(!sidebar.classList.contains("open")));
    backdrop.addEventListener("click", () => { setMenu(false); menu.focus(); });
    document.addEventListener("keydown", e => {
      if (e.key === "Escape" && sidebar.classList.contains("open")) { setMenu(false); menu.focus(); }
    });
    window.addEventListener("resize", () => { if (window.innerWidth > 690) setMenu(false); });
  }
  document.querySelectorAll("[data-password-toggle]").forEach(button => {
    button.addEventListener("click", () => {
      const input = document.getElementById(button.dataset.passwordToggle);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      button.textContent = show ? "Hide" : "Show";
      button.setAttribute("aria-pressed", String(show));
      button.setAttribute("aria-label", (show ? "Hide " : "Show ") + (input.id === "password" ? "password" : "confirmation password"));
    });
  });
  const password = document.querySelector("#password");
  const confirmPassword = document.querySelector("#confirm-password");
  if (password && confirmPassword) {
    const validateMatch = () => {
      confirmPassword.setCustomValidity(confirmPassword.value && password.value !== confirmPassword.value ? "Passwords do not match." : "");
    };
    password.addEventListener("input", validateMatch);
    confirmPassword.addEventListener("input", validateMatch);
  }
  document.querySelectorAll("form[data-confirm]").forEach(form => {
    form.addEventListener("submit", e => { if (!confirm(form.dataset.confirm)) e.preventDefault(); });
  });
  const input = document.querySelector("#food-image");
  if (input) {
    const zone = document.querySelector("#dropzone");
    const preview = document.querySelector("#preview");
    let objectUrl;
    input.addEventListener("change", () => {
      const file = input.files[0];
      if (!file) {
        if (objectUrl) URL.revokeObjectURL(objectUrl);
        preview.removeAttribute("src"); preview.hidden = true;
        document.querySelector("#upload-copy").hidden = false;
        document.querySelector("#file-name").textContent = "";
        return;
      }
      if (!["image/jpeg", "image/png", "image/webp"].includes(file.type) || file.size > 10 * 1024 * 1024) {
        input.value = "";
        input.dispatchEvent(new Event("change"));
        alert("Choose a JPEG, PNG or WebP image no larger than 10 MB.");
        return;
      }
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      objectUrl = URL.createObjectURL(file);
      preview.src = objectUrl;
      preview.hidden = false;
      document.querySelector("#upload-copy").hidden = true;
      document.querySelector("#file-name").textContent = file.name;
    });
    zone.addEventListener("dragover", e => {e.preventDefault(); zone.classList.add("dragging")});
    zone.addEventListener("dragleave", () => zone.classList.remove("dragging"));
    zone.addEventListener("drop", e => {
      e.preventDefault(); zone.classList.remove("dragging");
      if (e.dataTransfer.files.length) {
        input.files = e.dataTransfer.files;
        input.dispatchEvent(new Event("change"));
      }
    });
    const form = document.querySelector("#prediction-form");
    form.addEventListener("submit", () => {
      const btn = document.querySelector("#predict-button");
      btn.textContent = "Analyzing image…"; btn.disabled = true;
    });
  }
  const canvas = document.querySelector("#learning");
  const data = document.querySelector("#learning-data");
  if (canvas && data) {
    const h = JSON.parse(data.textContent), ctx = canvas.getContext("2d");
    const w = canvas.width, ht = canvas.height, pad = { left: 44, top: 14, right: 14, bottom: 32 };
    const a = h.freshness_accuracy || [], b = h.val_freshness_accuracy || [];
    const n = Math.max(a.length,b.length);
    if (!n) return;
    ctx.font = "12px system-ui"; ctx.textBaseline = "middle";
    for (let j=0;j<=5;j++) {
      const y=pad.top+(ht-pad.top-pad.bottom)*j/5;
      ctx.strokeStyle="#e0e9e3";ctx.beginPath();ctx.moveTo(pad.left,y);ctx.lineTo(w-pad.right,y);ctx.stroke();
      ctx.fillStyle="#697c73";ctx.fillText((100-20*j)+"%",5,y);
    }
    const x = i => pad.left+(w-pad.left-pad.right)*i/Math.max(1,n-1);
    [[a,"#26764a"],[b,"#dd9c38"]].forEach(([series,color])=>{
      ctx.strokeStyle=color;ctx.lineWidth=3;ctx.beginPath();
      series.forEach((v,i)=>{const y=pad.top+(1-v)*(ht-pad.top-pad.bottom);i?ctx.lineTo(x(i),y):ctx.moveTo(x(i),y);});
      ctx.stroke();
      series.forEach((v,i)=>{ctx.fillStyle=color;ctx.beginPath();ctx.arc(x(i),pad.top+(1-v)*(ht-pad.top-pad.bottom),2.5,0,Math.PI*2);ctx.fill();});
    });
    ctx.fillStyle="#697c73";ctx.fillText("Epoch 1",pad.left,ht-12);
    ctx.textAlign="right";ctx.fillText("Epoch "+n,w-pad.right,ht-12);
  }
});
