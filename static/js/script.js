const COLORS = {
  positif: "rgba(34,197,94,0.8)",
  negatif: "rgba(239,68,68,0.8)",
};

const MONTH_NAMES = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];

let komentarChart;

let currentRange = "daily";
let currentPlatform = "";
let currentMonth = "";
let currentDay = "";

document.addEventListener("DOMContentLoaded", () => {
  initSentimentChart();
  initKomentarChart();
  initGlobalFilters();
});

function initSentimentChart() {
  const el = document.getElementById("combinedChart");
  if (!el || !window.chartData) return;

  new Chart(el, {
    type: "bar",
    data: {
      labels: ["Positif", "Negatif"],
      datasets: [
        {
          data: [window.chartData.positif || 0, window.chartData.negatif || 0],
          backgroundColor: [COLORS.positif, COLORS.negatif],
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true },
      },
    },
  });
}

function initKomentarChart() {
  const el = document.getElementById("komentarChart");
  if (!el || !window.chartData) return;

  komentarChart = new Chart(el, {
    type: "bar",
    data: {
      labels: [],
      datasets: [],
    },
    options: {
      responsive: true,
      scales: {
        x: { stacked: false },
        y: {
          stacked: false,
          beginAtZero: true,
          title: {
            display: true,
            text: "Jumlah Komentar",
          },
        },
      },
    },
  });

  updateAllCharts();
}

function initGlobalFilters() {
  document.getElementById("filterRange")?.addEventListener("change", (e) => {
    currentRange = e.target.value;
    updateAllCharts();
  });

  document.getElementById("filterPlatform")?.addEventListener("change", (e) => {
    currentPlatform = e.target.value;
    updateAllCharts();
  });

  document.getElementById("filterMonth")?.addEventListener("change", (e) => {
    currentMonth = e.target.value;
    updateAllCharts();
  });

  document.getElementById("filterDay")?.addEventListener("change", (e) => {
    currentDay = e.target.value;
    updateAllCharts();
  });
}

function updateAllCharts() {
  const timeline = window.chartData.timeline || {};
  const grouped = {};
  const orderedKeys = [];

  Object.entries(timeline).forEach(([date, platforms]) => {
    const d = new Date(date);
    if (isNaN(d)) return;

    if (currentMonth !== "" && d.getMonth().toString() !== currentMonth) return;

    if (currentDay !== "" && d.getDay().toString() !== currentDay) return;

    let key;

    if (currentRange === "yearly") {
      key = `${d.getFullYear()}`;
    } else if (currentRange === "monthly") {
      key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
    } else if (currentRange === "weekly") {
      const week = Math.ceil(d.getDate() / 7);
      key = `${d.getFullYear()}-${d.getMonth()}-W${week}`;
    } else {
      key = date;
    }

    if (!grouped[key]) {
      grouped[key] = { positif: 0, negatif: 0 };
      orderedKeys.push(key);
    }

    Object.entries(platforms).forEach(([platform, val]) => {
      if (currentPlatform && platform !== currentPlatform) return;

      grouped[key].positif += val.positif || 0;
      grouped[key].negatif += val.negatif || 0;
    });
  });

  orderedKeys.sort((a, b) => {
    return new Date(a) - new Date(b);
  });

  const labels = orderedKeys.map((k) => {
    if (currentRange === "weekly") {
      const [y, m, w] = k.split("-");
      return `Minggu ${w.replace("W", "")} ${MONTH_NAMES[m]} ${y}`;
    }

    if (currentRange === "monthly") {
      const [y, m] = k.split("-");
      return `${MONTH_NAMES[m - 1]} ${y}`;
    }

    if (currentRange === "yearly") {
      return k;
    }

    return k;
  });

  komentarChart.data.labels = labels;

  komentarChart.data.datasets = [
    {
      label: "Positif",
      data: orderedKeys.map((k) => grouped[k].positif),
      backgroundColor: COLORS.positif,
    },
    {
      label: "Negatif",
      data: orderedKeys.map((k) => grouped[k].negatif),
      backgroundColor: COLORS.negatif,
    },
  ];

  komentarChart.update();
}