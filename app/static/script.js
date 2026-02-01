let selectedFeedbackId = null;
let analyticsChart = null;

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Fetch API Key
    try {
        const response = await fetch('/api/get-key');
        const data = await response.json();
        document.getElementById('apiKey').value = data.key;

        // 2. Fetch Initial Queue
        await fetchFromDB();
    } catch (e) {
        console.error("Initialization failed:", e);
    }
});

async function fetchFromDB() {
    const apiKey = document.getElementById('apiKey').value;
    const dbList = document.getElementById('dbList');

    try {
        const response = await fetch('/feedback/raw', {
            headers: { 'X-API-Key': apiKey }
        });

        if (!response.ok) throw new Error("Database fetch failed");

        const data = await response.json();

        if (!Array.isArray(data) || data.length === 0) {
            dbList.innerHTML = '<div class="db-item">No pending feedback found.</div>';
            return;
        }

        dbList.innerHTML = data.map(item => `
            <div class="db-item" id="item-${item.id}" onclick="selectFeedback(${item.id}, '${item.feedback_text.replace(/'/g, "\\'")}')">
                <i data-lucide="message-circle" style="width: 14px; opacity: 0.5;"></i>
                <span>${item.feedback_text.substring(0, 50)}${item.feedback_text.length > 50 ? '...' : ''}</span>
            </div>
        `).join('');

        // Re-init icons for dynamic items
        if (window.lucide) lucide.createIcons();

    } catch (e) {
        dbList.innerHTML = `<div class="db-item" style="color: #ef4444;">Error: ${e.message}</div>`;
    }
}

function selectFeedback(id, text) {
    document.querySelectorAll('.db-item').forEach(el => el.classList.remove('selected'));
    const selectedEl = document.getElementById(`item-${id}`);
    if (selectedEl) selectedEl.classList.add('selected');

    document.getElementById('feedbackInput').value = text;
    document.getElementById('feedbackDisplay').innerText = text;
    document.getElementById('feedbackDisplay').style.fontStyle = 'normal';
    document.getElementById('feedbackDisplay').style.color = 'var(--text-primary)';

    selectedFeedbackId = id;
}

async function analyzeFeedback() {
    if (!selectedFeedbackId) {
        alert("Please pick a feedback from the queue first!");
        return;
    }

    const apiKey = document.getElementById('apiKey').value;
    const btn = document.getElementById('analyzeBtn');
    const panel = document.getElementById('analysisPanel');

    const originalBtnText = btn.innerHTML;
    btn.innerHTML = '<i data-lucide="loader-2" class="pulse" style="width: 18px; margin-right: 8px;"></i> Analyzing...';
    if (window.lucide) lucide.createIcons();
    btn.disabled = true;

    try {
        const response = await fetch(`/feedback/analyze-db/${selectedFeedbackId}`, {
            method: 'POST',
            headers: { 'X-API-Key': apiKey }
        });

        if (!response.ok) throw new Error("Analysis failed");

        const data = await response.json();

        // 1. Show Panel
        panel.classList.add('visible');

        // 2. Update Text Fields
        updateResultsUI(data);

        // 3. Update Chart
        updateChart(data);

        // 4. Cleanup UI
        document.getElementById('feedbackInput').value = "";
        document.getElementById('feedbackDisplay').innerText = "Select a ticket from the queue to analyze...";
        document.getElementById('feedbackDisplay').style.fontStyle = 'italic';
        document.getElementById('feedbackDisplay').style.color = 'var(--text-secondary)';

        selectedFeedbackId = null;
        await fetchFromDB();

    } catch (e) {
        alert("Analysis Error: " + e.message);
    } finally {
        btn.innerHTML = originalBtnText;
        btn.disabled = false;
        if (window.lucide) lucide.createIcons();
    }
}

function updateResultsUI(data) {
    const sVal = document.getElementById('sentimentValue');
    const pVal = document.getElementById('priorityValue');

    const sentiment = data.sentiment.toLowerCase();
    const priority = data.priority.toLowerCase();

    sVal.innerText = data.sentiment;
    sVal.className = `value text-${sentiment}`;

    pVal.innerText = data.priority;
    pVal.className = `value text-${priority === 'high' ? 'negative' : (priority === 'medium' ? 'neutral' : 'positive')}`;

    document.getElementById('issueValue').innerText = data.issue_category;
    document.getElementById('actionValue').innerText = data.recommended_action;
}

function updateChart(data) {
    const ctx = document.getElementById('analyticsChart').getContext('2d');

    // Convert Priority to score for graph
    const priorityScores = { 'LOW': 30, 'MEDIUM': 60, 'HIGH': 90 };
    const priorityScore = priorityScores[data.priority] || 50;
    const confidenceScore = data.confidence * 100;

    if (analyticsChart) {
        analyticsChart.destroy();
    }

    analyticsChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Confidence', 'Priority Impact'],
            datasets: [{
                label: 'Metrics',
                data: [confidenceScore, 100 - confidenceScore],
                backgroundColor: [
                    '#6366f1',
                    'rgba(255, 255, 255, 0.05)'
                ],
                borderWidth: 0,
                cutout: '80%',
                borderRadius: 20
            }, {
                label: 'Priority',
                data: [priorityScore, 100 - priorityScore],
                backgroundColor: [
                    '#0ea5e9',
                    'rgba(255, 255, 255, 0.05)'
                ],
                borderWidth: 0,
                cutout: '65%',
                borderRadius: 20
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        padding: 20,
                        font: { family: 'Outfit', size: 12 },
                        usePointStyle: true
                    }
                },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#fff',
                    bodyColor: '#94a3b8',
                    padding: 12,
                    cornerRadius: 12
                }
            }
        }
    });
}

async function submitNewRaw() {
    const text = document.getElementById('newFeedbackText').value;
    const apiKey = document.getElementById('apiKey').value;

    if (!text.trim()) {
        alert("Enter some text first!");
        return;
    }

    const injectBtn = document.querySelector('.btn-icon');
    const originalIcon = injectBtn.innerHTML;
    injectBtn.innerHTML = '<i data-lucide="loader-2" class="pulse" style="width: 14px;"></i>';
    if (window.lucide) lucide.createIcons();

    try {
        const response = await fetch('/feedback/submit-raw', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': apiKey
            },
            body: JSON.stringify({ feedback_text: text })
        });

        if (!response.ok) throw new Error("Failed to add feedback");

        document.getElementById('newFeedbackText').value = "";
        await fetchFromDB(); // Refresh queue
    } catch (e) {
        alert("Error: " + e.message);
    } finally {
        injectBtn.innerHTML = originalIcon;
        if (window.lucide) lucide.createIcons();
    }
}

