const analyzeUrl = "http://127.0.0.1:8000/api/v1/analyze";
const verdictLabels = new Map([
  ["likely_real", "Likely real"],
  ["uncertain", "Uncertain"],
  ["likely_false", "Likely false"],
  ["likely_scam", "Likely scam"],
]);

const form = document.querySelector("#check-form");
const claim = document.querySelector("#claim");
const button = document.querySelector("#check-button");
const status = document.querySelector("#status");
const result = document.querySelector("#result");
const verdict = document.querySelector("#verdict");
const score = document.querySelector("#score");
const explanation = document.querySelector("#explanation");

claim.addEventListener("input", () => {
  status.textContent = "";
  status.removeAttribute("data-error");
  result.hidden = true;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (button.disabled) return;

  const text = claim.value.trim();
  result.hidden = true;
  status.removeAttribute("data-error");

  if (!text) {
    status.setAttribute("data-error", "");
    status.textContent = "Paste some text to check.";
    claim.focus();
    return;
  }

  claim.readOnly = true;
  button.disabled = true;
  button.textContent = "Checking...";
  status.textContent = "Checking your text.";

  try {
    const response = await fetch(analyzeUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, lang: "en" }),
      signal: AbortSignal.timeout(15_000),
    });
    if (!response.ok) throw new Error("Analysis request failed");

    const analysis = await response.json();
    const label = verdictLabels.get(analysis.verdict);
    if (!label || !Number.isInteger(analysis.score) || analysis.score < 0 ||
        analysis.score > 100 || typeof analysis.explanation_en !== "string") {
      throw new Error("Invalid analysis response");
    }

    verdict.textContent = label;
    score.textContent = analysis.score + "/100";
    explanation.textContent = analysis.explanation_en;
    result.hidden = false;
    status.textContent = "Mock result ready. Verdict is " + label + ".";
  } catch {
    status.setAttribute("data-error", "");
    status.textContent = "Check failed. Make sure the local mock backend is running, then try again.";
  } finally {
    claim.readOnly = false;
    button.disabled = false;
    button.textContent = "Check";
  }
});
