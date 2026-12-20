// Contact: the form posts to a Google Apps Script web app (site/apps-script/Code.gs), which
// emails the message to contact@. The form's data-endpoint is the web app's /exec address.
const contactForm = $("contact-form");
const contactStatus = $("contact-status");
const contactOpened = Date.now();
const FALLBACK = "Please write to contact@polylabs-research.net instead.";

function contactSay(text, kind) {
  contactStatus.textContent = text;
  contactStatus.className = kind ? `note ${kind}` : "note";
}

const topic = $("topic");
const sendButton = contactForm.querySelector("button[type=submit]");
const preview = !["polylabs-research.net", "www.polylabs-research.net"].includes(location.hostname)
  || location.protocol !== "https:" || !contactForm.dataset.endpoint;
$("preview-warning").hidden = !preview;
sendButton.textContent = preview ? "Test form" : "Send message";
function showGuidance() {
  $("guidance").hidden = topic.value !== "partner-search";
  $("demo-guidance").hidden = topic.value !== "investigations";
}
function selectTopic() {
  if (location.hash === "#partner-search") topic.value = "partner-search";
  if (location.hash === "#investigations") topic.value = "investigations";
  showGuidance();
}
selectTopic();
window.addEventListener("hashchange", selectTopic);
topic.addEventListener("change", showGuidance);
contactForm.addEventListener("submit", async e => {
  e.preventDefault();
  if (!contactForm.elements.message.value.trim()) {
    contactSay("Please include your message.", "bad");
    contactForm.elements.message.focus();
    return;
  }
  if (preview) {
    contactSay("Preview complete. Nothing was sent.", "ok");
    return;
  }
  const endpoint = contactForm.dataset.endpoint;
  const body = new URLSearchParams(new FormData(contactForm));
  body.set("message", topic.selectedOptions[0].textContent + "\n\n" + body.get("message"));
  sendButton.disabled = true;
  contactSay("Sending…");
  try {
    // The existing delivery script discards submissions under three seconds.
    const delay = 3000 - (Date.now() - contactOpened);
    if (delay > 0) await new Promise(resolve => setTimeout(resolve, delay));
    body.set("t", String(Date.now() - contactOpened));
    const reply = await (await fetch(endpoint, { method: "POST", body })).json();
    if (!reply.ok) throw new Error(reply.error);
    contactForm.reset();
    selectTopic();
    contactSay("Sent. Thank you, we will reply to the address you gave.", "ok");
  } catch {
    contactSay(`That did not send. ${FALLBACK}`, "bad");
  } finally {
    sendButton.disabled = false;
  }
});
sendButton.disabled = false;
