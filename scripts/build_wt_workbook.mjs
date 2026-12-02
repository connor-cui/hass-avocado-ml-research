// Update derived image fields while preserving every original observation cell.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url);
const moduleRoot=process.argv[2] ?? path.join(process.env.USERPROFILE,
  '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const {FileBlob,SpreadsheetFile}=await import(pathToFileURL(
  require.resolve('@oai/artifact-tool',{paths:[moduleRoot]})).href);
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.join(root,'results/image_detection/wt_research');
const destination=path.join(root,'data/experimental/Ethylene_Integrated_536_With_Hue.xlsx');
const rows=JSON.parse(await fs.readFile(path.join(output,'enriched_observations.json'),'utf8')).observations;
const execution=JSON.parse(await fs.readFile(path.join(output,'execution.json'),'utf8'));
if(rows.length!==536 || execution.reviewed_crop_count!==execution.crop_count)
  throw new Error('Execute and review the complete image workflow before updating the workbook.');
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(destination));
const main=wb.worksheets.getItem('Integrated_Data');
const cells=main.getRange('A1:P537').values;
const lookup=new Map(rows.map(row=>[row.measurement_id,row]));
if(lookup.size!==536) throw new Error('Duplicate observation IDs');
const ordered=[];
const seen=new Set();
for(const values of cells.slice(1)) {
  const row=lookup.get(values[12]);
  if(!row || seen.has(row.measurement_id) || values[11]!==row.dataset_id ||
     values[1]!==row.day || values[2]!==row.ethylene ||
     values[3]!==row.temperature || values[4]!==row.std_dev)
    throw new Error('Workbook identity or original numeric values differ from the audited inventory.');
  seen.add(row.measurement_id);
  ordered.push(row);
}
main.getRange('G2:G537').values=ordered.map(r=>[r.verified_image_availability]);
main.getRange('K2:K537').values=ordered.map(r=>[r.hue_opencv]);
main.getRange('N2:P537').values=ordered.map(r=>[r.image_match_class,r.image_status,r.image_source]);
main.getRange('K2:K537').setNumberFormat('0.00');

const paired=ordered.filter(r=>r.hue_opencv!==null);
const results=wb.worksheets.getItem('Image_Results');
const oldRange=results.getUsedRange();
const previousStyle=results.tables.items[0]?.style;
for(const table of [...results.tables.items]) table.delete();
oldRange.clear({applyTo:'contents'});
const matrix=[['Dataset ID','Day','Ethylene (µL/kg/h)','Hue Angle','Photos','Match','Time Origin','Measurement ID'],
  ...paired.map(r=>[r.dataset_id,r.day,r.ethylene,r.hue_opencv,r.image_count,r.image_match_class,r.time_origin,r.measurement_id])];
results.getRange(`A1:H${matrix.length}`).values=matrix;
const table=results.tables.add(`A1:H${matrix.length}`,true,'PairedImageResults');
if(previousStyle) table.style=previousStyle;
results.getRange(`C2:C${matrix.length}`).setNumberFormat('0.0###');
results.getRange(`D2:D${matrix.length}`).setNumberFormat('0.00');
results.getRange(`E2:E${matrix.length}`).setNumberFormat('0');

const guide=wb.worksheets.getItem('Image_Guide');
const guideCells=guide.getRange('A1:B18').values;
const revised={
  'Start here':`Image_Results lists ${paired.length} group/day hues from ${execution.crop_count} accepted photos. Integrated_Data preserves all 536 original observations.`,
  'Detector':'Reviewed visible fruit boundary places the existing area-derived square 10% below center. Calyx/scar exclusions change sampled pixels only. Boundaries under stems and blurred edges remain approximate.',
  'Original pixels':'Hue uses unchanged RGB crop pixels. A one-pixel interior margin, dark/low-saturation filtering and a 96th-percentile brightness threshold limit edge and glare contamination.',
  'Blank Hue Angle':'No defensible photo/day match, a retrieval gap, or rejected fruit boundary. The contour audit removed 17 previously populated hues. Missing values remain blank.',
  'Image provenance':'results/image_detection/wt_research/mask_review.html',
};
for(let i=1;i<guideCells.length;i++)
  if(revised[guideCells[i][0]]) guide.getRange(`B${i+1}`).values=[[revised[guideCells[i][0]]]];
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Image_Results!A1:F5',tableMaxRows:5,tableMaxCols:6,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
for(const [sheetName,range,name] of [['Image_Results','A1:F12','workbook_after_hue.png'],
  ['Image_Guide','A6:B11','workbook_guide.png']]) {
  const preview=await wb.render({sheetName,range,format:'png',scale:1.25});
  await fs.writeFile(path.join(output,name),new Uint8Array(await preview.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(destination);
console.log(`Updated ${paired.length} hue rows; ${536-paired.length} blank. ${destination}`);
