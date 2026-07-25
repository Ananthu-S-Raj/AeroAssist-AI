const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

const folderPathInput = document.getElementById("folderPathInput");
const runReviewBtn = document.getElementById("runReviewBtn");
const loadBackendPathBtn = document.getElementById("loadBackendPathBtn");
const loadFrontendPathBtn = document.getElementById("loadFrontendPathBtn");
const reviewMessage = document.getElementById("reviewMessage");
const reviewLoading = document.getElementById("reviewLoading");
const reviewEmptyState = document.getElementById("reviewEmptyState");
const reviewContent = document.getElementById("reviewContent");

function showMessage(message, type = "success") {
  reviewMessage.textContent = message;
  reviewMessage.className = `feedback ${type}`;
}

function hideMessage() {
  reviewMessage.textContent = "";
  reviewMessage.className = "feedback hidden";
}

function setLoading(isLoading, message = "Running AI code review...") {
  reviewLoading.textContent = message;
  reviewLoading.classList.toggle("hidden", !isLoading);
}

function statusClassName(value) {
  const normalized = String(value || "neutral").toLowerCase();
  if (normalized.includes("critical")) return "rejected";
  if (normalized.includes("high")) return "incomplete";
  if (normalized.includes("medium")) return "submitted";
  return "ready";
}

function renderRecommendations(recommendations) {
  const container = document.getElementById("reviewRecommendations");
  if (!recommendations.length) {
    container.innerHTML = '<div class="empty-state"><strong>No recommendations</strong>No recommendations were generated for the selected folder.</div>';
    return;
  }
  container.innerHTML = recommendations
    .map((item) => `<article class="issue-item"><p>${item}</p></article>`)
    .join("");
}

function renderFileSummaries(fileSummaries) {
  const container = document.getElementById("reviewFileSummaries");
  if (!fileSummaries.length) {
    container.innerHTML = '<div class="empty-state"><strong>No file summaries</strong>No supported files were found in the selected folder.</div>';
    return;
  }
  container.innerHTML = fileSummaries
    .map(
      (item) => `
        <article class="activity-item file-summary-card">
          <div class="file-summary-card-header">
            <div>
              <h4>${item.file_path}</h4>
              <p class="subtle-text">${item.language}</p>
            </div>
            <span class="status-badge ${statusClassName(item.severity)}">${item.severity}</span>
          </div>
          <div class="file-summary-meta">
            <span>Quality Score: ${item.quality_score}</span>
            <span>Findings: ${item.findings_count}</span>
          </div>
        </article>
      `,
    )
    .join("");
}

function renderFindings(findings) {
  const container = document.getElementById("reviewFindings");
  if (!findings.length) {
    container.innerHTML = '<div class="empty-state"><strong>No findings</strong>No findings were generated for the selected folder.</div>';
    return;
  }
  container.innerHTML = findings
    .map(
      (item) => `
        <article class="issue-item">
          <strong>${item.category} • ${item.severity}</strong>
          <p>${item.file_path}${item.line_hint ? ` (line ${item.line_hint})` : ""}</p>
          <p>${item.summary}</p>
          <p><em>Recommendation:</em> ${item.recommendation}</p>
        </article>
      `,
    )
    .join("");
}

function renderReport(report) {
  reviewEmptyState.classList.add("hidden");
  reviewContent.classList.remove("hidden");

  document.getElementById("reviewFolder").textContent = report.folder_path;
  document.getElementById("reviewMeta").textContent = `${report.scanned_file_count} files scanned`;
  document.getElementById("reviewScore").textContent = report.quality_score;
  document.getElementById("reviewReadiness").textContent = report.overall_readiness;
  document.getElementById("reviewScannedFiles").textContent = report.scanned_file_count;
  document.getElementById("reviewLanguages").textContent = report.scanned_languages.join(", ") || "No supported languages";
  document.getElementById("reviewAiMode").textContent = report.ai_mode;

  const severityBadge = document.getElementById("reviewSeverityBadge");
  severityBadge.textContent = report.severity;
  severityBadge.className = `status-badge ${statusClassName(report.severity)}`;

  renderRecommendations(report.recommendations || []);
  renderFileSummaries(report.file_summaries || []);
  renderFindings(report.findings || []);
}

async function runReview() {
  const folderPath = folderPathInput.value.trim();
  if (!folderPath) {
    showMessage("Enter a workspace-relative folder path.", "error");
    return;
  }

  hideMessage();
  setLoading(true);

  try {
    const response = await fetch(`${API_BASE_URL}/code-review`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ folder_path: folderPath }),
    });
    const payload = await response.json();
    if (!response.ok || payload?.success === false) {
      throw new Error(payload?.message || "Code review failed.");
    }
    renderReport(payload.data);
    showMessage("Code review completed successfully.", "success");
  } catch (error) {
    showMessage(error.message, "error");
  } finally {
    setLoading(false);
  }
}

runReviewBtn?.addEventListener("click", runReview);
loadBackendPathBtn?.addEventListener("click", () => {
  folderPathInput.value = "src/backend";
});
loadFrontendPathBtn?.addEventListener("click", () => {
  folderPathInput.value = "src/frontend";
});
