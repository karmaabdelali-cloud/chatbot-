const fs = require('fs');
const path = require('path');

// Read DOCX as a zip (DOCX is a ZIP file containing XML)
const AdmZip = require('adm-zip');

const docxPath = path.join(__dirname, '..', 'PFE.docx');
const zip = new AdmZip(docxPath);
const entries = zip.getEntries();

// Find the document.xml entry which contains the main text
const docEntry = entries.find(e => e.entryName === 'word/document.xml');
if (docEntry) {
    let xml = docEntry.getData().toString('utf8');
    // Strip XML tags to get plain text
    let text = xml.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    fs.writeFileSync(path.join(__dirname, 'docx_output.txt'), text, 'utf8');
    console.log('Done - extracted text from DOCX');
} else {
    console.log('Could not find document.xml in DOCX');
}
