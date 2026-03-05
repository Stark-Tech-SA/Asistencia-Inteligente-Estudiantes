let html5QrCode;
let scanning = false;
let chart;

const nombreEstudiante = document.getElementById("nombreEstudiante");
const horaRegistro = document.getElementById("horaRegistro");
const estadoRegistro = document.getElementById("estadoRegistro");
const resultado = document.getElementById("resultado");
const mensaje = document.getElementById("mensaje");

async function registrarAsistencia(idEstudiante) {
  const docente = document.getElementById("docente").value.trim() || "Docente";

  const res = await fetch("/api/asistencia/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id_estudiante: idEstudiante, docente }),
  });

  const data = await res.json();

  resultado.classList.remove("hidden");

  if (!res.ok) {
    mensaje.textContent = data.error || "No se pudo registrar";
    return;
  }

  nombreEstudiante.textContent = data.nombre;
  horaRegistro.textContent = data.hora;
  estadoRegistro.textContent = data.estado;
  estadoRegistro.className = `estado-${data.estado.toLowerCase()}`;
  mensaje.textContent = "Registro guardado correctamente";

  await cargarDashboard();
}

async function iniciarEscaneo() {
  if (scanning) return;
  html5QrCode = new Html5Qrcode("reader");
  scanning = true;

  await html5QrCode.start(
    { facingMode: "environment" },
    { fps: 10, qrbox: { width: 240, height: 240 } },
    async (decodedText) => {
      await registrarAsistencia(decodedText);
    },
    () => {}
  );
}

async function detenerEscaneo() {
  if (!html5QrCode || !scanning) return;
  await html5QrCode.stop();
  await html5QrCode.clear();
  scanning = false;
}

function renderChart(porCurso) {
  const labels = Object.keys(porCurso);
  const puntuales = labels.map((curso) => porCurso[curso].PUNTUAL || 0);
  const tardes = labels.map((curso) => porCurso[curso].TARDE || 0);
  const ausentes = labels.map((curso) => porCurso[curso].AUSENTE || 0);

  const ctx = document.getElementById("chartCursos").getContext("2d");

  if (chart) chart.destroy();

  chart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Puntual", data: puntuales, backgroundColor: "#067647" },
        { label: "Tarde", data: tardes, backgroundColor: "#f59e0b" },
        { label: "Ausente", data: ausentes, backgroundColor: "#dc2626" },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom" } },
      scales: { y: { beginAtZero: true } },
    },
  });
}

async function cargarDashboard() {
  const res = await fetch("/api/dashboard/today");
  const data = await res.json();

  document.getElementById("stTotal").textContent = data.total_estudiantes;
  document.getElementById("stPresentes").textContent = data.presentes;
  document.getElementById("stTardes").textContent = data.tardes;
  document.getElementById("stAusentes").textContent = data.ausentes;
  document.getElementById("stPorcentaje").textContent = `${data.porcentaje_asistencia}%`;

  renderChart(data.por_curso || {});
}

document.getElementById("btnScan").addEventListener("click", iniciarEscaneo);
document.getElementById("btnStop").addEventListener("click", detenerEscaneo);

cargarDashboard();
setInterval(cargarDashboard, 20000);
