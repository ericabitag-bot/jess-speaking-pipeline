/**
 * Shared "Mark applied / Skip" store for Jess's speaking dashboard.
 *
 * Paste this into the Google Sheet "Jess Speaking Pipeline — Marks"
 * (Extensions → Apps Script), then Deploy → New deployment → Web app,
 * Execute as: Me, Who has access: Anyone. Put the /exec URL in
 * data/settings.json as "status_url".
 *
 *   GET <url>                                   → {ok, marks: {id: {status, updated}}}
 *   GET <url>?action=set&id=..&status=..&event=.. → saves one mark
 *
 * Only stores applied / skip / new per opportunity id. No personal data.
 */
const STATUSES = ['new', 'applied', 'skip'];
const MAX_ROWS = 1000;

function doGet(e) {
  const p = (e && e.parameter) || {};
  try {
    if (p.action === 'set') return json_(setMark_(p));
    return json_({ok: true, marks: readMarks_()});
  } catch (err) {
    return json_({ok: false, error: String(err && err.message || err)});
  }
}

function readMarks_() {
  const rows = sheet_('Marks').getDataRange().getValues().slice(1);
  const marks = {};
  rows.forEach(r => {
    const id = String(r[0] || '').trim();
    const status = String(r[2] || '').trim();
    if (id && STATUSES.indexOf(status) >= 0) {
      marks[id] = {status: status, updated: r[3] instanceof Date ? r[3].toISOString() : String(r[3] || '')};
    }
  });
  return marks;
}

function setMark_(p) {
  const id = String(p.id || '').trim();
  const status = String(p.status || '').trim();
  if (!/^[a-z0-9][a-z0-9-]{0,119}$/.test(id)) return {ok: false, error: 'bad id'};
  if (STATUSES.indexOf(status) < 0) return {ok: false, error: 'bad status'};
  const event = plain_(p.event).slice(0, 200);
  const now = new Date().toISOString();

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const marks = sheet_('Marks');
    const ids = marks.getRange(1, 1, Math.max(marks.getLastRow(), 1), 1).getValues().map(r => String(r[0]));
    const row = ids.indexOf(id) + 1;
    if (row > 1) {
      marks.getRange(row, 3, 1, 2).setValues([[status, now]]);
      if (event) marks.getRange(row, 2).setValue(event);
    } else {
      if (marks.getLastRow() >= MAX_ROWS) return {ok: false, error: 'sheet full'};
      marks.appendRow([id, event, status, now]);
    }
    const hist = sheet_('History');
    if (hist.getLastRow() < MAX_ROWS * 5) hist.appendRow([now, id, event, status]);
  } finally {
    lock.releaseLock();
  }
  return {ok: true, id: id, status: status, updated: now};
}

// Text only: stop anything that looks like a formula from being run by Sheets.
function plain_(s) {
  s = String(s || '').replace(/[\r\n\t]+/g, ' ').trim();
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function sheet_(name) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  return ss.getSheetByName(name) || ss.insertSheet(name);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
