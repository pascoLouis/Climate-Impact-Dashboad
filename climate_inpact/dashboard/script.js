// Theme Toggle Logic
const themeBtn = document.getElementById('theme-btn');
const moonIcon = document.getElementById('moon-icon');
const sunIcon = document.getElementById('sun-icon');
let currentTheme = 'dark'; // Default setup

themeBtn.addEventListener('click', () => {
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.body.setAttribute('data-theme', currentTheme);
    
    if (currentTheme === 'dark') {
        moonIcon.classList.add('active');
        sunIcon.classList.remove('active');
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.scale.grid.color = 'rgba(255, 255, 255, 0.05)';
    } else {
        sunIcon.classList.add('active');
        moonIcon.classList.remove('active');
        Chart.defaults.color = '#6b7280';
        Chart.defaults.scale.grid.color = 'rgba(0, 0, 0, 0.05)';
    }
    
    // Rerender all charts to apply theme colors
    Object.values(Chart.instances).forEach(chart => chart.update());
});


// Initialization
document.addEventListener('DOMContentLoaded', () => {
    // Set default chart theme
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Outfit', sans-serif";
    Chart.defaults.scale.grid.color = 'rgba(255, 255, 255, 0.05)';

    // Load Data using PapaParse
    Papa.parse("../climate_impact_clean_v2.csv", {
        download: true,
        header: true,
        dynamicTyping: true,
        skipEmptyLines: true,
        complete: function(results) {
            const data = results.data;
            processData(data);
        },
        error: function(error) {
            console.error("Error fetching CSV file:", error);
            // Also notify UI
            document.getElementById('kpi-temp').innerText = "Data Error";
        }
    });
});

function processData(data) {
    // Arrays for charts
    const dates = [];
    const temps = [];
    const aqi = [];
    const rain = [];
    const co2 = [];

    // KPI accumulators
    let totalTemp = 0;
    let maxAqi = -Infinity;
    let totalRain = 0;
    let totalCO2 = 0;
    
    data.forEach(row => {
        dates.push(row.date);
        temps.push(row.temperature);
        aqi.push(row.aqi);
        rain.push(row.rainfall_mm);
        co2.push(row.co2_ppm);

        // Calculate KPIs
        totalTemp += row.temperature;
        if(row.aqi > maxAqi) maxAqi = row.aqi;
        totalRain += row.rainfall_mm;
        totalCO2 += row.co2_ppm;
    });

    const numRows = data.length;
    
    // Update KPI UI
    document.getElementById('kpi-temp').innerText = `${(totalTemp / numRows).toFixed(1)}°C`;
    document.getElementById('kpi-aqi').innerText = maxAqi.toFixed(1);
    document.getElementById('kpi-rain').innerText = `${totalRain.toFixed(1)} mm`;
    document.getElementById('kpi-co2').innerText = `${Math.round(totalCO2 / numRows)} ppm`;

    // Render Charts
    renderCharts(dates, temps, aqi, rain, co2);
}

function renderCharts(dates, temps, aqi, rain, co2) {
    // Common Line Chart Options
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false }
        },
        elements: {
            point: { radius: 3, hitRadius: 10, hoverRadius: 6 }
        }
    };

    // 1. Temperature Chart
    new Chart(document.getElementById('tempChart'), {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Temperature (°C)',
                data: temps,
                borderColor: '#ef4444',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                borderWidth: 2,
                tension: 0.4,
                fill: true
            }]
        },
        options: commonOptions
    });

    // 2. AQI Chart
    new Chart(document.getElementById('aqiChart'), {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'AQI',
                data: aqi,
                borderColor: '#8b5cf6',
                backgroundColor: 'rgba(139, 92, 246, 0.4)',
                borderWidth: 2,
                tension: 0.2,
                fill: true
            }]
        },
        options: {
            ...commonOptions,
            plugins: {
                legend: { display: false },
                annotation: {
                    // Optional annotation logic could go here if plugin included
                }
            }
        }
    });

    // 3. Rainfall Bar Chart
    new Chart(document.getElementById('rainChart'), {
        type: 'bar',
        data: {
            labels: dates,
            datasets: [{
                label: 'Rainfall (mm)',
                data: rain,
                backgroundColor: '#3b82f6',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            }
        }
    });

    // 4. CO2 Trend
    new Chart(document.getElementById('co2Chart'), {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'CO2 (ppm)',
                data: co2,
                borderColor: '#10b981',
                borderWidth: 2,
                borderDash: [5, 5],
                tension: 0.1
            }]
        },
        options: commonOptions
    });
}
