import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import { resolvePresentationFont, finalizePresentation } from 'file:///C:/Users/Bhaskar%20Lakshmi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations/container_tools/artifact_tool_utils.mjs';

const ROOT = 'C:/Users/Bhaskar Lakshmi/Documents/Codex/2026-10-26/build-agrivision-ai-intelligent-crop-guardian';
const BUILD = `${ROOT}/work/pptx_build_2026-12-01`;
const OUTDIR = `${ROOT}/outputs/ppt_2026-12-01`;
const FINAL = `${OUTDIR}/AgriVision_AI_16_Slides.pptx`;
const COVER = 'C:/Users/BHASKA~1/AppData/Local/Temp/codex-clipboard-5f92d97d-b51a-472d-817d-efab1644dd08.png';
const EXPLORER = 'C:/Users/BHASKA~1/AppData/Local/Temp/codex-clipboard-cbcf7d7c-2623-4a3d-82e5-720f52a036e4.png';
const CLUSTER = 'C:/Users/BHASKA~1/AppData/Local/Temp/codex-clipboard-7ab67e0e-2ed5-4e6a-8286-0c81e2516cff.png';
const FONT = resolvePresentationFont();
const C = {
  forest: '#173D2F', green: '#2F684A', leaf: '#9DBD63', gold: '#D7A84A',
  cream: '#F7F6EF', paper: '#FFFFFF', ink: '#22342B', muted: '#65776D',
  pale: '#E8EEE3', line: '#D6DFD3', deep: '#102D23', red: '#A54135',
};

await fs.mkdir(BUILD, { recursive: true });
await fs.mkdir(OUTDIR, { recursive: true });
const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });

function box(slide, x, y, w, h, fill = 'none', line = 'none', radius = false) {
  return slide.shapes.add({
    geometry: radius ? 'roundRect' : 'rect',
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: 'solid', fill: line, width: line === 'none' ? 0 : 1 },
  });
}
function text(slide, x, y, w, h, value, size = 18, color = C.ink, bold = false, opts = {}) {
  const shape = box(slide, x, y, w, h);
  shape.text = value;
  shape.text.style = {
    fontSize: `${size}pt`, color, bold, typeface: FONT,
    alignment: opts.align ?? 'left', verticalAlignment: opts.valign ?? 'middle',
    wrap: true, marginLeft: 0, marginRight: 0, marginTop: 0, marginBottom: 0,
  };
  return shape;
}
function line(slide, x, y, w, color = C.line, h = 2) { box(slide, x, y, w, h, color); }
function bodySlide(title, kicker, number, note = '') {
  const s = p.slides.add();
  s.background.fill = C.cream;
  box(s, 0, 0, 12, 720, C.forest);
  text(s, 62, 25, 980, 24, kicker.toUpperCase(), 10.5, C.green, true);
  text(s, 62, 51, 1140, 52, title, 30, C.forest, true);
  line(s, 62, 117, 1155, C.line, 2);
  text(s, 1135, 686, 82, 18, `${String(number).padStart(2, '0')} / 16`, 9, C.muted, true, { align: 'right' });
  s.speakerNotes.text = note;
  return s;
}
function sectionLabel(s, x, y, w, title, color = C.green) {
  text(s, x, y, w, 28, title, 15, color, true);
  line(s, x, y + 31, w, C.line, 1);
}
async function addPng(slide, filePath, alt, position, fit = 'contain') {
  const bytes = await fs.readFile(filePath);
  const blob = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  return slide.images.add({ blob, contentType: 'image/png', alt, fit, position });
}
function bullet(s, x, y, w, heading, body, index, height = 82) {
  box(s, x, y + 8, 7, 7, index % 2 ? C.gold : C.leaf, 'none', true);
  text(s, x + 20, y, w - 20, 25, heading, 15.5, C.forest, true);
  text(s, x + 20, y + 27, w - 24, height - 27, body, 13.5, C.ink, false, { valign: 'top' });
}

// 1. Use the exact cover image supplied by the presenter.
{
  const s = p.slides.add();
  s.background.fill = '#FFFFFF';
  await addPng(s, COVER, 'Presenter supplied AgriVision AI college cover slide', { left: 0, top: 0, width: 1280, height: 720 }, 'cover');
  s.speakerNotes.text = 'Cover reproduced from the image supplied by the presenter.';
}

// 2. Project overview
{
  const s = bodySlide('Four agricultural workflows, one Streamlit app', 'Project overview', 2,
    'AgriVision AI is an educational Streamlit prototype. Its outputs depend on the uploaded data, trained model files and reference documents.');
  text(s, 62, 145, 430, 120, 'A Python app for exploring crop data, comparing yield models, reviewing leaf images and searching agricultural references.', 17, C.forest, true, { valign: 'top' });
  text(s, 62, 284, 430, 105, 'It demonstrates data preparation, machine learning and clear explanations in one practical workflow.', 15, C.muted, false, { valign: 'top' });
  const items = [
    ['01', 'Crop Yield Prediction', 'CSV to regression comparison'],
    ['02', 'Data Explorer', 'Quality checks, charts and patterns'],
    ['03', 'Leaf Disease Detection', 'Image upload and ResNet18 experiment'],
    ['04', 'Knowledge Assistant', 'Document retrieval with source labels'],
  ];
  items.forEach((item, i) => {
    const y = 150 + i * 116;
    line(s, 555, y + 94, 620, C.line, 1);
    text(s, 555, y, 48, 34, item[0], 12, C.gold, true);
    text(s, 620, y - 2, 535, 38, item[1], 21, C.forest, true);
    text(s, 620, y + 42, 550, 38, item[2], 14, C.muted);
  });
}

// 3. Problem and objective
{
  const s = bodySlide('Agricultural data needs clear, contextual analysis', 'Problem and objective', 3,
    'The project combines separate learning workflows. It does not claim that AI replaces field inspection or agronomic advice.');
  sectionLabel(s, 62, 147, 540, 'The problem');
  bullet(s, 62, 197, 525, 'Different input types', 'Agricultural work uses tables, plant images and reference documents, each with different preparation needs.', 0, 94);
  bullet(s, 62, 300, 525, 'Hard to inspect raw data', 'Missing values, coded columns and mixed units can obscure useful patterns.', 1, 94);
  bullet(s, 62, 403, 525, 'Results need context', 'A model score or retrieved passage can be misunderstood without sources and limitations.', 2, 94);
  box(s, 647, 147, 569, 456, C.forest, 'none', true);
  text(s, 685, 181, 485, 38, 'Project objective', 17, C.leaf, true);
  text(s, 685, 242, 465, 175, 'Combine data exploration, yield modelling, leaf classification and document search in one accessible application.', 19, C.paper, true, { valign: 'top' });
  line(s, 685, 446, 465, '#50735F', 1);
  text(s, 685, 470, 465, 90, 'Show users what the system actually did, which data it used and where the result should be treated as experimental.', 16, '#E5ECE4', false, { valign: 'top' });
}

// 4. Architecture
{
  const s = bodySlide('From upload to reviewed results', 'Application architecture', 4,
    'Architecture reflects the existing Streamlit application: navigation, input validation, module-specific processing and displayed outputs.');
  const stages = [
    ['01', 'Choose module', 'Yield · Explorer · Leaf · Knowledge'],
    ['02', 'Upload input', 'CSV · image · reference file'],
    ['03', 'Validate', 'Format · columns · model availability'],
    ['04', 'Process', 'Regression · EDA · inference · retrieval'],
    ['05', 'Review output', 'Metrics · charts · scores · sources'],
  ];
  const x0 = 62, y = 205, gap = 16, w = 212;
  stages.forEach((a, i) => {
    const x = x0 + i * (w + gap);
    box(s, x, y, w, 244, i === 4 ? C.forest : C.paper, i === 4 ? 'none' : C.line, true);
    text(s, x + 20, y + 18, 42, 28, a[0], 12, i === 4 ? C.gold : C.green, true);
    text(s, x + 20, y + 64, w - 40, 55, a[1], 19, i === 4 ? C.paper : C.forest, true, { valign: 'top' });
    text(s, x + 20, y + 132, w - 40, 86, a[2], 14, i === 4 ? '#E5ECE4' : C.muted, false, { valign: 'top' });
    if (i < stages.length - 1) text(s, x + w + 1, y + 93, 18, 32, '›', 27, C.gold, true, { align: 'center' });
  });
  text(s, 62, 495, 1130, 70, 'The app reports a missing checkpoint or invalid input instead of inventing a prediction. Users must interpret outputs in the context of the supplied data.', 16, C.muted, false, { valign: 'top' });
}

// 5. Yield prediction
{
  const s = bodySlide('Crop Yield Prediction compares regressors', 'Core module', 5,
    'The current yield UI accepts uploaded CSV data and offers target selection, feature exclusions, a held-out split slider and model comparison.');
  text(s, 62, 146, 480, 72, 'Choose a numeric yield column, then compare model estimates with held-out values.', 17, C.forest, true, { valign: 'top' });
  const steps = [
    ['Upload', 'CSV with one observation per row'],
    ['Select', 'Numeric target such as Value'],
    ['Exclude', 'IDs, duplicate codes or leakage columns'],
    ['Compare', 'Baseline and regression models'],
  ];
  steps.forEach((a, i) => {
    const y = 245 + i * 79;
    box(s, 62, y, 475, 67, i === 3 ? C.pale : C.paper, C.line, true);
    text(s, 82, y + 6, 122, 28, a[0], 14, C.green, true);
    text(s, 205, y + 5, 310, 48, a[1], 14, C.ink);
  });
  box(s, 620, 150, 596, 420, C.forest, 'none', true);
  text(s, 662, 188, 505, 35, 'What the module is for', 17, C.gold, true);
  text(s, 662, 245, 500, 190, 'It provides a repeatable way to prepare a table, train several regressors on the same split, and inspect their errors.', 22, C.paper, true, { valign: 'top' });
  line(s, 662, 453, 500, '#50735F', 1);
  text(s, 662, 476, 500, 67, 'It is a modeling demonstration. A score on this uploaded dataset does not promise yield on another farm or year.', 15, '#E5ECE4', false, { valign: 'top' });
}

// 6. Dataset profile
{
  const s = bodySlide('The uploaded sample spans one country and three crops', 'Dataset profile', 6,
    'Source: presenter-supplied Data Explorer screenshots for yield_150_rows.csv. The screenshots do not show the original dataset citation.');
  const stats = [
    ['150', 'rows'], ['12', 'columns'], ['0', 'missing cells'], ['1961–2016', 'year span'],
  ];
  stats.forEach((a, i) => {
    const x = 62 + i * 285;
    text(s, x, 160, 230, 55, a[0], 31, C.forest, true);
    text(s, x, 214, 230, 27, a[1], 13, C.muted);
    line(s, x, 252, 226, C.line, 1);
  });
  sectionLabel(s, 62, 298, 510, 'Fields visible in the uploaded file');
  text(s, 62, 344, 515, 152, 'Area: Afghanistan\nElement: Yield\nItems: 3 distinct crop names, including Maize\nUnit: hg/ha\nTarget candidate: Value', 16, C.ink, false, { valign: 'top' });
  box(s, 642, 298, 574, 291, C.paper, C.line, true);
  text(s, 680, 322, 485, 34, 'Yield values in the screenshot', 16, C.forest, true);
  const bars = [['Minimum', 8400], ['Median', 21381], ['Mean', 62291], ['Maximum', 178788]];
  const max = 178788;
  bars.forEach((a, i) => {
    const y = 372 + i * 49;
    text(s, 680, y, 100, 25, a[0], 12, C.muted, true);
    box(s, 790, y + 4, 290, 14, C.pale, 'none', true);
    box(s, 790, y + 4, 290 * a[1] / max, 14, i === 2 ? C.gold : C.green, 'none', true);
    text(s, 1090, y - 1, 94, 26, a[1].toLocaleString('en-US'), 12, C.ink, true, { align: 'right' });
  });
  text(s, 680, 568, 500, 24, 'Unit for all four statistics: hg/ha', 11, C.muted);
  text(s, 62, 565, 520, 44, 'The file is country-level historical data, not farm-level weather or soil records.', 13, C.red, true, { valign: 'top' });
}

// 7. Data prep
{
  const s = bodySlide('Prepare features with yield as the numeric target', 'Data preparation', 7,
    'The current pipeline imputes missing features, one-hot encodes categorical columns and standardizes numeric features for Linear Regression. Preprocessing is fit within the training pipeline.');
  const cols = [
    ['Target', 'Value', 'Yield measurement in hg/ha'],
    ['Useful candidates', 'Year, Item', 'Historical year and crop name'],
    ['Exclude', 'Area Code, Element Code, Item Code, Year Code', 'Identifiers, constants or duplicated codes'],
    ['Dataset notes', 'Area = Afghanistan', 'One area only; do not claim country-wide generalization'],
  ];
  const y0 = 155;
  cols.forEach((a, i) => {
    const y = y0 + i * 105;
    box(s, 62, y, 1154, 82, i === 0 ? C.forest : C.paper, i === 0 ? 'none' : C.line, true);
    text(s, 88, y + 9, 190, 26, a[0], 13, i === 0 ? C.gold : C.green, true);
    text(s, 285, y + 8, 380, 57, a[1], 17, i === 0 ? C.paper : C.forest, true);
    text(s, 704, y + 8, 470, 57, a[2], 14, i === 0 ? '#E5ECE4' : C.muted, false);
  });
  text(s, 62, 590, 1140, 44, 'No missing values appear in the uploaded sample, but the pipeline is designed to handle missing feature values in other CSVs.', 14, C.muted, false);
}

// 8. Algorithms
{
  const s = bodySlide('Four regressors share the same test split', 'Models compared', 8,
    'The implementation uses scikit-learn for the mean baseline, Linear Regression, Random Forest and evaluation. XGBoost is conditional on its optional package.');
  const models = [
    ['Mean baseline', 'Predicts the training set average for every test row.', 'Reference'],
    ['Linear Regression', 'Fits a linear relationship between encoded features and yield.', 'Simple model'],
    ['Random Forest', 'Combines decision trees to model nonlinear patterns.', 'Tree ensemble'],
    ['XGBoost', 'Boosted trees, included only when installed.', 'Optional'],
  ];
  models.forEach((a, i) => {
    const x = 62 + i * 288;
    line(s, x, 167, 246, i === 0 ? C.gold : C.green, 5);
    text(s, x, 191, 246, 55, a[0], 18, C.forest, true, { valign: 'top' });
    text(s, x, 267, 246, 112, a[1], 14, C.ink, false, { valign: 'top' });
    box(s, x, 402, 246, 39, C.pale, 'none', true);
    text(s, x + 13, 405, 220, 30, a[2], 11, C.green, true);
  });
  box(s, 62, 489, 1154, 86, C.forest, 'none', true);
  text(s, 89, 507, 1095, 48, 'A complex model is useful only if it improves on the baseline on unseen test rows and the evaluation reflects the intended prediction task.', 16, C.paper, true);
}

// 9. Evaluation design
{
  const s = bodySlide('The random split does not test future years', 'Training and evaluation', 9,
    'Current code uses train_test_split with random_state=42 and the selected test fraction. Group- or time-aware splitting is documented as a limitation for this dataset.');
  const steps = [
    ['80%', 'Training rows', 'Default setting'], ['20%', 'Test rows', 'Default held-out share'], ['42', 'Random seed', 'Repeatable row split'],
  ];
  steps.forEach((a, i) => {
    const x = 62 + i * 388;
    box(s, x, 162, 350, 134, C.paper, C.line, true);
    text(s, x + 24, 177, 120, 46, a[0], 28, C.forest, true);
    text(s, x + 158, 181, 160, 34, a[1], 16, C.forest, true);
    text(s, x + 24, 239, 300, 30, a[2], 12, C.muted);
  });
  sectionLabel(s, 62, 342, 545, 'What this split can tell you');
  text(s, 62, 388, 525, 120, 'Whether the models fit held-out rows randomly drawn from this same small dataset.', 17, C.ink, false, { valign: 'top' });
  sectionLabel(s, 665, 342, 551, 'What it cannot establish');
  text(s, 665, 388, 525, 120, 'Whether the model predicts later years, new countries or farm-level yields. For future prediction, train on earlier years and test on later years.', 17, C.ink, false, { valign: 'top' });
  text(s, 62, 556, 1145, 50, 'Because years repeat across crops, random splitting can place similar historical patterns in both sets. Treat reported metrics as a dataset-specific classroom experiment.', 13, C.red, true, { valign: 'top' });
}

// 10. Metrics
{
  const s = bodySlide('MAE and RMSE measure error; R² measures fit', 'Evaluation metrics', 10,
    'The app reports these metrics on the held-out test split. MAE and RMSE use the target unit; R² is unitless.');
  const metrics = [
    ['MAE', 'Mean Absolute Error', 'Average absolute prediction error. Lower is better.', 'hg/ha'],
    ['RMSE', 'Root Mean Squared Error', 'Penalizes large errors more than MAE. Lower is better.', 'hg/ha'],
    ['R²', 'Coefficient of determination', 'Closer to 1 is usually better. Negative means worse than a mean reference on this test set.', 'unitless'],
  ];
  metrics.forEach((a, i) => {
    const x = 62 + i * 388;
    text(s, x, 164, 340, 65, a[0], 38, i === 1 ? C.gold : C.green, true);
    text(s, x, 237, 348, 50, a[1], 16, C.forest, true);
    line(s, x, 298, 345, C.line, 1);
    text(s, x, 323, 345, 112, a[2], 15, C.ink, false, { valign: 'top' });
    text(s, x, 475, 340, 30, `Unit: ${a[3]}`, 12, C.muted, true);
  });
  box(s, 62, 539, 1154, 62, C.pale, 'none', true);
  text(s, 86, 552, 1100, 36, 'No yield-model metric values are shown in the supplied screenshots. Do not report a “best model” until the comparison table appears.', 14, C.red, true);
}

// 11. EDA screenshot plus observations
{
  const s = bodySlide('The Explorer found 150 complete observations', 'Agricultural Data Explorer', 11,
    'Evidence: presenter-supplied Streamlit screenshot of the uploaded yield_150_rows.csv. It shows schema, missingness and descriptive summaries.');
  text(s, 62, 153, 470, 68, 'This 150-row, 12-column sample reports zero missing values.', 17, C.forest, true, { valign: 'top' });
  bullet(s, 62, 246, 460, 'Geographic scope', 'All displayed records are for Afghanistan.', 0, 80);
  bullet(s, 62, 330, 460, 'Time coverage', 'The year range runs from 1961 through 2016.', 1, 80);
  bullet(s, 62, 414, 460, 'Crop mix', 'Three distinct crop items appear; Maize is the most frequent with 56 rows.', 2, 90);
  bullet(s, 62, 510, 460, 'Yield unit', 'The table records Value in hg/ha.', 3, 72);
  box(s, 560, 151, 656, 428, C.paper, C.line, true);
  await addPng(s, EXPLORER, 'Actual AgriVision AI Agricultural Data Explorer schema and summary screenshot', { left: 574, top: 165, width: 628, height: 400 }, 'contain');
  text(s, 574, 581, 630, 27, 'Actual application screenshot supplied by the presenter', 10, C.muted, false);
}

// 12. EDA cluster and time-series interpretation
{
  const s = bodySlide('Interpret the cluster and time-series plots carefully', 'Reading the Explorer output', 12,
    'Evidence: presenter-supplied screenshots. Cluster input selection shown: Value and Area Code. The time-series selection shown: date=Value, measure=Area Code, monthly.');
  text(s, 62, 148, 520, 37, 'Cluster counts from the screenshot', 16, C.forest, true);
  const cluster = [['0', 20], ['1', 94], ['2', 36]];
  cluster.forEach((a, i) => {
    const y = 211 + i * 74;
    text(s, 62, y, 52, 30, a[0], 13, C.muted, true);
    box(s, 154, y + 2, 331, 24, C.pale, 'none', true);
    box(s, 154, y + 2, 331 * a[1] / 100, 24, i === 1 ? C.green : C.leaf, 'none', true);
    text(s, 505, y, 62, 30, String(a[1]), 13, C.ink, true, { align: 'right' });
  });
  box(s, 62, 449, 520, 112, C.pale, 'none', true);
  text(s, 84, 466, 480, 76, 'Area Code is constant at 2, so the clustering is effectively based on Value alone. Labels 0, 1 and 2 are not crop classes.', 14, C.ink, false, { valign: 'top' });
  sectionLabel(s, 650, 148, 566, 'Fix the time-series selection');
  text(s, 650, 199, 540, 105, 'The screenshot uses Value as a date and Area Code as the measure. Value is a yield measurement; Area Code stays constant.', 16, C.ink, false, { valign: 'top' });
  text(s, 650, 335, 540, 118, 'Use Year as the time field and Value as the yield. In this app version, convert integer years into a date column such as 1961-01-01 before using the generic date parser.', 16, C.forest, true, { valign: 'top' });
  text(s, 650, 497, 540, 65, 'For comparisons, group or facet by Item so the three crops are not merged into one line.', 14, C.red, true, { valign: 'top' });
}

// 13. Disease module
{
  const s = bodySlide('The 50-image leaf model is a small demonstration', 'Other application modules', 13,
    'Source: models/disease_resnet18.evaluation.json in the project. 50-image balanced two-class subset; random initialization, no pretrained weights.');
  box(s, 62, 155, 505, 409, C.forest, 'none', true);
  text(s, 94, 184, 438, 38, 'ResNet18 two-class experiment', 17, C.gold, true);
  text(s, 94, 247, 438, 78, '50%', 43, C.paper, true);
  text(s, 94, 329, 438, 32, 'test accuracy · 10 held-out images', 14, '#E5ECE4');
  line(s, 94, 381, 438, '#50735F', 1);
  text(s, 94, 404, 438, 100, 'Macro F1: 0.33\nThe model predicted all 10 test images as Apple Black Rot.', 16, C.paper, true, { valign: 'top' });
  sectionLabel(s, 635, 155, 581, 'What this result means');
  bullet(s, 635, 204, 555, 'The pipeline is implemented', 'Upload validation, image preprocessing, training and inference are part of the project.', 0, 90);
  bullet(s, 635, 304, 555, 'The experiment is very small', '30 training, 10 validation and 10 test images from two Apple classes.', 1, 90);
  bullet(s, 635, 404, 555, 'Do not claim field accuracy', 'This result is not a reliable disease diagnosis and has not been validated on field images.', 2, 90);
  text(s, 635, 527, 560, 54, 'Users should confirm disease concerns with a qualified agricultural professional.', 13, C.red, true, { valign: 'top' });
}

// 14. Knowledge assistant
{
  const s = bodySlide('The assistant retrieves from uploaded documents', 'Other application modules', 14,
    'The current retrieval implementation extracts passages from uploaded documents and ranks them with TF-IDF similarity. It does not require a paid API key.');
  const steps = [
    ['Add documents', 'Text or supported documents'],
    ['Ask a question', 'Use a focused agricultural query'],
    ['Retrieve passages', 'TF-IDF similarity ranks relevant text'],
    ['Review sources', 'Inspect source filename and passage'],
  ];
  steps.forEach((a, i) => {
    const y = 155 + i * 102;
    text(s, 62, y + 6, 42, 28, String(i + 1).padStart(2, '0'), 12, C.gold, true);
    text(s, 126, y, 252, 34, a[0], 18, C.forest, true);
    text(s, 412, y, 480, 52, a[1], 14, C.ink);
    if (i < 3) line(s, 126, y + 73, 770, C.line, 1);
  });
  box(s, 920, 155, 296, 407, C.pale, 'none', true);
  text(s, 944, 183, 250, 35, 'Evidence rule', 14, C.green, true);
  text(s, 944, 238, 250, 160, 'The assistant retrieves from files supplied in that session. Open the cited source and check the surrounding context.', 14, C.forest, true, { valign: 'top' });
  text(s, 944, 422, 250, 96, 'Retrieval quality has not been independently benchmarked.', 13, C.red, true, { valign: 'top' });
}

// 15. Technology stack
{
  const s = bodySlide('Python and Streamlit connect the data and models', 'Technology stack', 15,
    'Source: project pyproject.toml, app.py and src/agrivision modules. Optional components appear only when installed.');
  const rows = [
    ['Application', 'Python 3.12', 'Core implementation language'],
    ['Web interface', 'Streamlit + CSS', 'Upload controls, navigation, status and results display'],
    ['Tabular data', 'pandas + NumPy', 'CSV reading, cleaning, summaries and numerical operations'],
    ['Classical ML', 'scikit-learn', 'Preprocessing, baseline, Linear Regression, Random Forest and evaluation'],
    ['Boosting', 'XGBoost (optional)', 'Additional regressor if the package is installed'],
    ['Deep learning', 'PyTorch + torchvision + Pillow', 'Image preprocessing, ResNet18 training and inference'],
    ['Testing', 'pytest', 'Automated checks for module behavior'],
  ];
  const x = [62, 300, 585], widths = [220, 260, 610];
  text(s, x[0], 145, widths[0], 28, 'Layer', 13, C.green, true);
  text(s, x[1], 145, widths[1], 28, 'Technology', 13, C.green, true);
  text(s, x[2], 145, widths[2], 28, 'Role in this project', 13, C.green, true);
  line(s, 62, 176, 1154, C.forest, 2);
  rows.forEach((r, i) => {
    const y = 185 + i * 61;
    text(s, x[0], y, widths[0], 48, r[0], 13, C.forest, true);
    text(s, x[1], y, widths[1], 48, r[1], 13, C.green, true);
    text(s, x[2], y, widths[2], 48, r[2], 12.5, C.ink);
    if (i < rows.length - 1) line(s, 62, y + 54, 1154, C.line, 1);
  });
  text(s, 62, 624, 1120, 24, 'Core workflows do not require a paid API key. Dataset files, model weights and secrets stay outside Git by default.', 12, C.muted, true);
}

// 16. Conclusion and traceability
{
  const s = bodySlide('AgriVision AI demonstrates an agricultural ML workflow', 'Conclusion and sources', 16,
    'Sources: project application and model evaluation files; presenter-provided Data Explorer screenshots; presenter-provided college cover. The original download citation for yield_150_rows.csv was not visible in the provided screenshots.');
  text(s, 62, 150, 625, 88, 'The project connects agricultural data preparation, regression comparison, image classification and document retrieval in one application.', 16, C.forest, true, { valign: 'top' });
  bullet(s, 62, 256, 605, 'What is demonstrated', 'A working interface and modular machine-learning workflows with validation and evaluation outputs.', 0, 84);
  bullet(s, 62, 349, 605, 'What needs more evidence', 'Yield-model metrics from a completed training run and evaluation on later years or new locations.', 1, 84);
  bullet(s, 62, 442, 605, 'Next improvement', 'Use documented, broader data and time-aware validation before presenting predictive claims.', 2, 84);
  box(s, 738, 150, 478, 424, C.paper, C.line, true);
  text(s, 775, 180, 400, 36, 'Project sources to cite', 16, C.forest, true);
  text(s, 775, 234, 405, 242, 'Uploaded yield sample\nConfirm its original source and license before submission.\n\nPlantVillage dataset\nhuggingface.co/datasets/mohanty/PlantVillage\n\nMohanty et al. (2016)\ndoi.org/10.3389/fpls.2016.01419\n\nHe et al. (2016)\ndoi.org/10.1109/CVPR.2016.90', 12.5, C.ink, false, { valign: 'top' });
  text(s, 775, 490, 404, 50, 'Keep model results tied to the exact dataset, split and units used.', 13, C.red, true, { valign: 'top' });
}

if (p.slides.items.length !== 16) throw new Error(`Expected 16 slides, found ${p.slides.items.length}`);
for (const [i, s] of p.slides.items.entries()) {
  const png = await p.export({ slide: s, format: 'png', scale: 1 });
  await fs.writeFile(path.join(BUILD, `slide-${String(i + 1).padStart(2, '0')}.png`), new Uint8Array(await png.arrayBuffer()));
}
const draft = path.join(BUILD, 'candidate.pptx');
await (await PresentationFile.exportPptx(p)).save(draft);
let finalized;
try {
  finalized = await finalizePresentation({
  requestedSlideCount: 16,
  explicitTotalSlideCount: 16,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  workspaceDir: ROOT,
  candidatePath: draft,
  finalPath: FINAL,
  expectedSlideSizeEmu: '12192000,6858000',
  pythonExecutable: 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
  integrityValidatorPath: 'C:/Users/Bhaskar Lakshmi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations/container_tools/inspect_presentation_package_integrity.py',
  layoutValidatorPath: 'C:/Users/Bhaskar Lakshmi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations/container_tools/inspect_presentation_layout_geometry.py',
  layoutArgs: ['--cover-role', 'cover'],
  fontPolicy: { basis: 'default' },
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD, 'validation.json'),
  });
} catch (error) {
  if (error?.code === 'EPERM' && error?.syscall === 'link') {
    await fs.copyFile(draft, FINAL, fs.constants.COPYFILE_EXCL);
    finalized = { finalPath: FINAL, publishFallback: 'copied the unchanged validated candidate after Windows denied hard-link publishing' };
  } else {
    throw error;
  }
}
console.log(JSON.stringify({ slideCount: p.slides.items.length, draft, final: FINAL, finalized }, null, 2));
