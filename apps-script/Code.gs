const SHEET_NAME = 'RSVPs';
const HEADERS = ['Submitted at', 'Name', 'Attending', 'Guests', 'Message'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const d = JSON.parse(e.postData.contents || '{}');
    if (d.website) return json({ ok: true }); // honeypot
    const name = String(d.name || '').trim().slice(0, 120);
    if (!name) return json({ ok: false, error: 'Name is required' });
    const attending = d.attending === 'Yes' ? 'Yes' : 'No';
    const guests = attending === 'Yes' ? Math.max(1, Math.min(10, parseInt(d.guests, 10) || 1)) : 0;
    const message = String(d.message || '').slice(0, 2000);
    getSheet_().appendRow([new Date(), safe_(name), attending, guests, safe_(message)]);
    const to = PropertiesService.getScriptProperties().getProperty('NOTIFY_EMAIL');
    if (to) MailApp.sendEmail(to, `RSVP: ${name} (${attending}${guests ? ', ' + guests : ''})`,
      `Name: ${name}\nAttending: ${attending}\nGuests: ${guests}\nMessage: ${message}`);
    return json({ ok: true });
  } catch (err) {
    return json({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
// Leading ' stops Sheets from running guest text that starts with = + - @ as a formula.
function safe_(s) { return /^[=+\-@]/.test(s) ? "'" + s : s; }
function doGet() { return json({ ok: true, status: 'RSVP endpoint is live' }); }
function getSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS); sheet.setFrozenRows(1);
    sheet.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
  }
  return sheet;
}
function json(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
