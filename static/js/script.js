// ===============================
// GRAFIK SENTIMEN
// ===============================

document.addEventListener("DOMContentLoaded", () => {
  const { positif, negatif } = window.chartData;

  const ctx = document.getElementById("combinedChart").getContext("2d");

  const positifGradient = ctx.createLinearGradient(0, 0, 0, 400);
  positifGradient.addColorStop(0, "rgba(34,197,94,0.9)");
  positifGradient.addColorStop(1, "rgba(34,197,94,0.4)");

  const negatifGradient = ctx.createLinearGradient(0, 0, 0, 400);
  negatifGradient.addColorStop(0, "rgba(239,68,68,0.9)");
  negatifGradient.addColorStop(1, "rgba(239,68,68,0.4)");

  new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Positif", "Negatif"],
      datasets: [
        {
          label: "Jumlah Sentimen",
          data: [positif, negatif],
          backgroundColor: [positifGradient, negatifGradient],
          borderRadius: 8,
          maxBarThickness: 60,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { precision: 0 },
        },
      },
    },
  });
});

// ===============================
// GRAFIK KOMENTAR + FILTER
// ===============================

let komentarChart; // buat global

document.addEventListener("DOMContentLoaded", () => {
  const ctx2 = document.getElementById("komentarChart").getContext("2d");

  komentarChart = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: window.chartData.labels,
      datasets: [
        {
          label: "Total Komentar",
          data: window.chartData.commentCounts,
          backgroundColor: "rgba(54, 162, 235, 0.5)",
          borderColor: "rgb(54, 162, 235)",
          borderWidth: 2,
        },
        {
          label: "Tren Komentar",
          type: "line",
          data: window.chartData.commentCounts,
          borderColor: "rgb(255, 99, 132)",
          borderWidth: 3,
          fill: false,
          tension: 0.3,
        },
      ],
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true,
        },
      },
    },
  });

  // Simpan data asli untuk filtering
  initializeFilter();
});

// ===============================
// FUNGSI FILTER DATA
// ===============================

// --- Filter Mingguan ---
function groupByWeek(labels, data) {
  const result = {};

  labels.forEach((date, i) => {
    const d = new Date(date);
    const year = d.getFullYear();

    // perhitungan minggu
    const week = Math.ceil(((d - new Date(year, 0, 1)) / 86400000 + new Date(year, 0, 1).getDay() + 1) / 7);

    const key = `${year}-W${week}`;
    result[key] = (result[key] || 0) + data[i];
  });

  return {
    labels: Object.keys(result),
    data: Object.values(result),
  };
}

// --- Filter Bulanan ---
function groupByMonth(labels, data) {
  const result = {};

  labels.forEach((date, i) => {
    const d = new Date(date);
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
    result[key] = (result[key] || 0) + data[i];
  });

  return {
    labels: Object.keys(result),
    data: Object.values(result),
  };
}

// --- Filter Tahunan ---
function groupByYear(labels, data) {
  const result = {};

  labels.forEach((date, i) => {
    const d = new Date(date);
    const key = `${d.getFullYear()}`;
    result[key] = (result[key] || 0) + data[i];
  });

  return {
    labels: Object.keys(result),
    data: Object.values(result),
  };
}

// ===============================
// EVENT HANDLER FILTER
// ===============================

function initializeFilter() {
  const originalLabels = window.chartData.labels;
  const originalData = window.chartData.commentCounts;

  document.getElementById("filterRange").addEventListener("change", function () {
    let type = this.value;
    let newData;

    if (type === "weekly") {
      newData = groupByWeek(originalLabels, originalData);
    } else if (type === "monthly") {
      newData = groupByMonth(originalLabels, originalData);
    } else if (type === "yearly") {
      newData = groupByYear(originalLabels, originalData);
    } else {
      newData = { labels: originalLabels, data: originalData };
    }

    komentarChart.data.labels = newData.labels;
    komentarChart.data.datasets[0].data = newData.data;
    komentarChart.data.datasets[1].data = newData.data;
    komentarChart.update();
  });
}
