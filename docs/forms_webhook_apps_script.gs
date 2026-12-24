/**
 * Google Apps Script receiver for TEDx ICAR-NAARM form submissions.
 *
 * 1. Create a Google Sheet. Extensions -> Apps Script. Paste this file.
 * 2. Project Settings -> Script properties: add SHARED_KEY = a long random string.
 * 3. Deploy -> New deployment -> Web app. Execute as: Me. Who has access: Anyone.
 * 4. In Streamlit secrets set forms.webhook_url to the /exec URL plus ?key=<SHARED_KEY>.
 *
 * Each form type gets its own tab: speaker, join, collaborate, enquiry.
 * Apps Script web apps cannot read request headers, so the shared key is
 * passed in the URL query string.
 */
function doPost(e) {
  var expected = PropertiesService.getScriptProperties().getProperty('SHARED_KEY');
  if (expected && (!e.parameter || e.parameter.key !== expected)) {
    return ContentService.createTextOutput('forbidden');
  }
  var body = JSON.parse(e.postData.contents);
  var book = SpreadsheetApp.getActive();
  var sheet = book.getSheetByName(body.kind) || book.insertSheet(body.kind);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(['submitted_at', 'id'].concat(Object.keys(body.data)));
  }
  var header = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  var row = header.map(function (h) {
    if (h === 'submitted_at') return body.submitted_at;
    if (h === 'id') return body.id;
    return body.data[h] || '';
  });
  sheet.appendRow(row);
  return ContentService.createTextOutput('ok');
}
