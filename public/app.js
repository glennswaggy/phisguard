const form = document.querySelector("#analyzer-form");
const content = document.querySelector("#content");
const emptyResult = document.querySelector(".empty-result");
const populatedResult = document.querySelector(".populated-result");
const severity = document.querySelector("#severity");
const scoreElement = document.querySelector("#score");
const riskFill = document.querySelector("#risk-fill");
const reasons = document.querySelector("#reasons");
const nextStep = document.querySelector("#next-step");

const samples = {
  urgent: "URGENT: Your account is suspended. Pay the overdue invoice of $480 now or lose access in 30 minutes: http://secure-payment-check.example/verify",
  delivery: "Your delivery is waiting. Pay a $2.99 redelivery fee and confirm your address: https://bit.ly/package-confirm",
  project: "Project notes for Tuesday: Please review the agenda before our meeting. We will discuss the launch timeline and finalize the draft.",
  link: "Hello, you have a delivery waiting. Confirm your address and password at hxxp://paypa1-security.example/signin"
};

document.querySelectorAll("[data-sample]").forEach((button) => {
  button.addEventListener("click", () => {
    content.value = samples[button.dataset.sample];
    charCount.textContent = String(content.value.length);
    content.focus();
    document.querySelector("#analyzer").scrollIntoView({ behavior: "smooth" });
  });
});

const charCount = document.querySelector("#char-count");
const clearContent = document.querySelector("#clear-content");

content.addEventListener("input", () => {
  charCount.textContent = String(content.value.length);
});

clearContent.addEventListener("click", () => {
  content.value = "";
  charCount.textContent = "0";
  emptyResult.hidden = false;
  populatedResult.hidden = true;
  content.focus();
});

content.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
    form.requestSubmit();
  }
});

function analyze(text) {
  const normalized = text.toLowerCase();
  const found = [];
  let score = 0;

  const checks = [
    [/\b(urgent|immediately|now|30 minutes|suspend(ed)?|account.*locked)\b/, 22, "Creates urgency or threatens immediate consequences"],
    [/\b(password|credential|login|social security|credit card|bank account)\b/, 24, "Requests sensitive account or payment information"],
    [/\b(pay|payment|invoice|fee|refund|wire|crypto)\b/, 18, "Uses a payment or money-transfer request"],
    [/\b(http:\/\/|hxxp:\/\/)\b/, 18, "Uses an insecure or disguised web link"],
    [/\b(bit\.ly|tinyurl|t\.co|shorturl)\b/, 16, "Uses a shortened URL that hides the destination"],
    [/\b(paypa1|micros0ft|g00gle|amaz0n|rnicrosoft)\b/, 20, "Contains lookalike names or misspelled brands"],
    [/\b(confirm|verify|click|download|open)\b/, 12, "Presses you to click or reveal information"],
    [/\b\d{1,3}(?:\.\d{1,3}){3}\b/, 18, "Contains a raw IP address instead of a normal domain"]
  ];

  checks.forEach(([pattern, points, reason]) => {
    if (pattern.test(normalized)) {
      score += points;
      found.push(reason);
    }
  });

  score = Math.min(100, score);
  let label = "Low concern";
  if (score >= 70) label = "High concern";
  else if (score >= 40) label = "Needs a look";
  else if (score > 0) label = "Possible concern";

  if (!found.length) found.push("No strong heuristic signals were detected");

  return {
    score,
    label,
    reasons: found,
    nextStep: score >= 40
      ? "Do not open links or share information. Verify through a known, official channel before responding."
      : "If the sender is unknown, verify the request independently. This result is advisory, not a guarantee."
  };
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = content.value.trim();

  if (!text) {
    content.focus();
    return;
  }

  const result = analyze(text);
  emptyResult.hidden = true;
  populatedResult.hidden = false;
  severity.textContent = result.label;
  scoreElement.textContent = String(result.score);
  riskFill.style.width = `${result.score}%`;
  reasons.replaceChildren(
    ...result.reasons.map((reason) => {
      const item = document.createElement("li");
      item.textContent = reason;
      return item;
    })
  );
  nextStep.textContent = result.nextStep;
});

const sharedContent = new URLSearchParams(window.location.search).get("content");
if (sharedContent !== null) {
  content.value = sharedContent;
  charCount.textContent = String(content.value.length);
  form.requestSubmit();
}
