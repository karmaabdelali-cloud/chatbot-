const fs = require('fs');
const pdf = require('pdf-parse');

const dataBuffer = fs.readFileSync('../Version_ameliore_PFE_chatBOT 2 (1).pdf');

pdf(dataBuffer).then(function(data) {
    fs.writeFileSync('output.txt', data.text);
    console.log('Done');
}).catch(function(error) {
    console.error(error);
});
