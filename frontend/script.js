const API_BASE = 'https://neuron-backend-bpdg.onrender.com';

const $ = id => document.getElementById(id);

const pages = ['home', 'learn', 'build', 'experiment'];

let architecture = [4, 6, 1];
let inputFeatureCount = 4;
let activeDatasetSource = 'default';
let pendingUploadId = null;
let lessonIndex = 0;
let lastLossHistory = [];

const lessons = [
    {
        title: 'What is a neural network?',
        lead: 'A neural network is a computer system that learns patterns from examples — a little like how we learn from experience.',
        label: 'A NETWORK, AT A GLANCE',
        caption: 'Information moves from left to right, layer by layer.',
        body: '<p>Imagine showing a computer hundreds of pictures of cats and dogs. Instead of writing every rule yourself, you give it examples. The network gradually discovers patterns that help it tell them apart.</p><p><b>Learn from examples, then use what you have learned.</b></p>',
        take: 'A neural network learns patterns from examples. It does not need you to write every rule by hand.'
    },
    {
        title: 'Meet a neuron',
        lead: 'A neuron is a tiny calculator. It receives information, gives each input an importance, and produces an output.',
        label: 'ONE NEURON, THREE IDEAS',
        caption: 'Inputs are combined, then passed through an activation function.',
        body: '<p>Think of deciding whether to carry an umbrella. You consider clues like the clouds and the weather forecast. A neuron does something similar: it receives inputs and combines them.</p><p><b>Weights</b> describe how important each input is. A <b>bias</b> gives the neuron an adjustable starting point.</p>',
        take: 'A neuron combines inputs using weights and a bias, then produces an output.'
    },
    {
        title: 'Layers work together',
        lead: 'Neurons are organised into layers. Each layer passes its work forward so the next layer can find more useful patterns.',
        label: 'THREE PARTS OF A NETWORK',
        caption: 'Input layer → hidden layer(s) → output layer.',
        body: '<p>The <b>input layer</b> receives the information. The <b>hidden layers</b> process it and learn useful patterns. The <b>output layer</b> gives the network its answer.</p><p>Connecting many small neurons lets the network learn patterns that a single neuron could not easily capture.</p>',
        take: 'Layers work together: receive information, process patterns, and produce an answer.'
    },
    {
        title: 'How does it learn?',
        lead: 'A network learns by making predictions, measuring its mistakes, and adjusting its internal values to improve.',
        label: 'THE LEARNING LOOP',
        caption: 'Predict → measure the error → adjust → try again.',
        body: '<p>During training, the network makes a prediction and compares it with the correct answer. The difference is measured using a <b>loss function</b>.</p><p>Then the network adjusts its weights and biases. Repeating this process helps it make better predictions over time.</p>',
        take: 'Training is a repeated cycle of predicting, checking mistakes, and adjusting.'
    }
];

// --------------------------------------------------
// NAVIGATION
// --------------------------------------------------

function showPage(name) {
    pages.forEach(page => {
        const section = $('page-' + page);
        if (section) section.classList.toggle('active', page === name);
    });

    document.querySelectorAll('[data-page]').forEach(button => {
        button.classList.toggle(
            'active',
            button.classList.contains('nav-item') &&
            button.dataset.page === name
        );
    });

    if ($('crumb')) {
        $('crumb').textContent =
            name.charAt(0).toUpperCase() + name.slice(1);
    }

    if ($('sidebar')) $('sidebar').classList.remove('open');

    if (name === 'build') drawNetwork();
    if (name === 'experiment') updateArchLabel();

    window.scrollTo({ top: 0, behavior: 'smooth' });
}

document.querySelectorAll('[data-page]').forEach(button => {
    button.addEventListener('click', () => {
        showPage(button.dataset.page);
    });
});

if ($('menuToggle')) {
    $('menuToggle').addEventListener('click', () => {
        $('sidebar').classList.toggle('open');
    });
}

// --------------------------------------------------
// LEARNING CENTRE
// --------------------------------------------------

function renderLesson() {
    const lesson = lessons[lessonIndex];

    $('lessonNum').textContent =
        String(lessonIndex + 1).padStart(2, '0');

    $('lessonProgress').textContent =
        `${String(lessonIndex + 1).padStart(2, '0')} / 04`;

    $('lessonTitle').textContent = lesson.title;
    $('lessonLead').textContent = lesson.lead;
    $('visualLabel').textContent = lesson.label;
    $('visualCaption').textContent = lesson.caption;
    $('lessonExplain').innerHTML = lesson.body;
    $('takeawayText').textContent = lesson.take;

    document.querySelectorAll('.lesson-tab').forEach((button, index) => {
        button.classList.toggle('selected', index === lessonIndex);
    });

    $('prevLesson').disabled = lessonIndex === 0;

    $('nextLesson').textContent =
        lessonIndex === 3
            ? 'Back to first lesson ↺'
            : 'Next lesson →';
}

document.querySelectorAll('[data-lesson]').forEach(button => {
    button.addEventListener('click', () => {
        lessonIndex = Number(button.dataset.lesson);
        renderLesson();
    });
});

$('prevLesson').addEventListener('click', () => {
    lessonIndex = Math.max(0, lessonIndex - 1);
    renderLesson();
});

$('nextLesson').addEventListener('click', () => {
    lessonIndex = lessonIndex === 3 ? 0 : lessonIndex + 1;
    renderLesson();
});

// --------------------------------------------------
// NETWORK BUILDER
// --------------------------------------------------

function makeNeuronControls() {
    const count = Number($('hiddenLayers').value);

    $('layerCount').textContent = count;

    const host = $('neuronControls');
    host.innerHTML = '';

    const previousValues = architecture.slice(1, -1);

    for (let i = 0; i < count; i++) {
        const value = previousValues[i] || 6;

        const wrapper = document.createElement('div');
        wrapper.className = 'neuron-setting';

        wrapper.innerHTML = `
            <label>
                Neurons in hidden layer ${i + 1}
                <strong id="neuronValue${i}">${value}</strong>
            </label>
            <input
                type="range"
                min="2"
                max="16"
                value="${value}"
                id="neuronRange${i}"
            >
        `;

        host.appendChild(wrapper);

        wrapper.querySelector('input').addEventListener('input', event => {
            architecture[i + 1] = Number(event.target.value);

            $(`neuronValue${i}`).textContent = event.target.value;

            syncArchitecture();
        });
    }

    architecture = [
        inputFeatureCount,
        ...Array.from({ length: count }, (_, i) => previousValues[i] || 6),
        1
    ];

    syncArchitecture();
}

function syncArchitecture() {
    architecture[0] = inputFeatureCount;
    architecture[architecture.length - 1] = 1;

    $('architectureText').textContent = architecture.join(' → ');

    $('totalNeurons').textContent =
        architecture.reduce((sum, value) => sum + value, 0);

    $('inputCount').textContent = inputFeatureCount;

    $('inputFeatureHint').textContent =
        `Input features from ${activeDatasetSource === 'default'
            ? 'the sample dataset'
            : 'your selected dataset'}`;

    updateArchLabel();
    drawNetwork();
}

function updateArchLabel() {
    $('experimentArchitecture').textContent =
        architecture.join(' → ');
}

function drawNetwork() {
    const svg = $('networkSvg');
    if (!svg) return;

    const width = 700;
    const height = 330;
    const margin = 55;

    const xGap = (width - 2 * margin) / (architecture.length - 1);

    const coordinates = [];

    architecture.forEach((number, layerIndex) => {
        const shown = Math.min(number, 8);
        const gap = 31;
        const total = (shown - 1) * gap;
        const start = (height - total) / 2;

        coordinates.push(
            Array.from({ length: shown }, (_, index) => ({
                x: margin + layerIndex * xGap,
                y: start + index * gap,
                extra: number > shown && index === shown - 1
                    ? `${number - shown + 1} more`
                    : ''
            }))
        );
    });

    let output = '';

    for (let i = 0; i < coordinates.length - 1; i++) {
        coordinates[i].forEach(first => {
            coordinates[i + 1].forEach(second => {
                output += `
                    <line
                        class="net-line"
                        x1="${first.x}"
                        y1="${first.y}"
                        x2="${second.x}"
                        y2="${second.y}"
                    />
                `;
            });
        });
    }

    coordinates.forEach((layer, layerIndex) => {
        layer.forEach(point => {
            const type =
                layerIndex === 0
                    ? 'input'
                    : layerIndex === architecture.length - 1
                        ? 'output'
                        : 'hidden';

            output += `
                <circle
                    class="net-node ${type}"
                    cx="${point.x}"
                    cy="${point.y}"
                    r="12"
                />
            `;

            if (point.extra) {
                output += `
                    <text
                        class="net-label"
                        x="${point.x + 20}"
                        y="${point.y + 4}"
                    >${point.extra}</text>
                `;
            }
        });
    });

    coordinates.forEach((layer, index) => {
        const label =
            index === 0
                ? 'INPUT'
                : index === architecture.length - 1
                    ? 'OUTPUT'
                    : `HIDDEN ${index}`;

        output += `
            <text
                class="net-label"
                x="${margin + index * xGap}"
                y="315"
                text-anchor="middle"
            >${label}</text>
        `;
    });

    svg.innerHTML = output;
}

$('hiddenLayers').addEventListener('input', makeNeuronControls);

$('resetNetwork').addEventListener('click', () => {
    $('hiddenLayers').value = 1;

    architecture = [inputFeatureCount, 6, 1];

    makeNeuronControls();

    toast('Starter network restored');
});

// --------------------------------------------------
// DATASET SELECTION
// --------------------------------------------------

function setDatasetMessage(message, type = '') {
    const element = $('datasetMessage');

    element.textContent = message;
    element.className = 'dataset-message ' + type;
}

function updateDatasetUI(info, source) {
    activeDatasetSource = source;

    inputFeatureCount = Number(
        info.feature_count ||
        info.feature_columns?.length ||
        4
    );

    architecture[0] = inputFeatureCount;

    $('datasetReady').textContent =
        source === 'default' ? 'DEFAULT READY' : 'YOUR DATA READY';

    $('datasetDescription').textContent =
        `${info.name || 'Selected dataset'} · ` +
        `${Number(info.rows).toLocaleString()} rows · ` +
        `${inputFeatureCount} input features · ` +
        `Target: ${info.target_column || 'Class'}.`;

    $('useDefaultDataset').classList.toggle(
        'active',
        source === 'default'
    );

    $('showUploadDataset').classList.toggle(
        'active',
        source === 'upload'
    );

    makeNeuronControls();
}

async function selectDefaultDataset() {
    try {
        const response = await fetch(`${API_BASE}/api/dataset/default`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Could not load sample dataset.');
        }

        pendingUploadId = null;

        $('uploadArea').hidden = true;
        $('datasetConfig').hidden = true;
        $('datasetPreview').hidden = true;

        updateDatasetUI(data, 'default');

        setDatasetMessage(
            'Sample dataset selected. A fresh random train/test split will be created each time you train.',
            'success'
        );

    } catch (error) {
        setDatasetMessage(error.message, 'error');
    }
}

$('useDefaultDataset').addEventListener(
    'click',
    selectDefaultDataset
);

$('showUploadDataset').addEventListener('click', () => {
    $('uploadArea').hidden = false;
    $('datasetConfig').hidden = true;
    $('datasetPreview').hidden = true;

    $('useDefaultDataset').classList.remove('active');
    $('showUploadDataset').classList.add('active');

    setDatasetMessage(
        'Choose a CSV file. We will preview it before using it.'
    );
});

$('datasetFile').addEventListener('change', () => {
    $('selectedFile').textContent =
        $('datasetFile').files[0]?.name || 'No file selected';
});

// --------------------------------------------------
// CSV UPLOAD
// --------------------------------------------------

$('uploadButton').addEventListener('click', async () => {
    const file = $('datasetFile').files[0];

    if (!file) {
        setDatasetMessage('Choose a CSV file first.', 'error');
        return;
    }

    const button = $('uploadButton');

    button.disabled = true;
    button.textContent = 'Uploading…';

    try {
        const form = new FormData();
        form.append('file', file);

        const response = await fetch(
            `${API_BASE}/api/dataset/upload`,
            {
                method: 'POST',
                body: form
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Upload failed.');
        }

        pendingUploadId = data.upload_id;

        $('targetColumn').innerHTML = data.columns
            .map(column => `
                <option value="${escapeHtml(column)}">
                    ${escapeHtml(column)}
                </option>
            `)
            .join('');

        $('targetColumn').value =
            data.columns[data.columns.length - 1];

        renderFeatureChoices(
            data.columns,
            $('targetColumn').value
        );

        renderPreview(
            data.columns,
            data.preview || []
        );

        $('datasetConfig').hidden = false;
        $('datasetPreview').hidden = false;

        setDatasetMessage(
            `Uploaded ${data.filename} — ${data.rows.toLocaleString()} rows found. Choose the column to predict.`,
            'success'
        );

    } catch (error) {
        setDatasetMessage(
            error.message.includes('Failed to fetch')
                ? 'Could not reach the API. Check that FastAPI is running.'
                : error.message,
            'error'
        );

    } finally {
        button.disabled = false;
        button.textContent = 'Upload and preview';
    }
});

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[character]);
}

function renderFeatureChoices(columns, target) {
    const host = $('featureColumns');

    host.innerHTML = '';

    columns
        .filter(column => column !== target)
        .forEach(column => {
            const label = document.createElement('label');

            const checkbox = document.createElement('input');

            checkbox.type = 'checkbox';
            checkbox.value = column;
            checkbox.checked = true;

            label.append(
                checkbox,
                document.createTextNode(column)
            );

            host.appendChild(label);
        });
}

$('targetColumn').addEventListener('change', () => {
    const columns = [
        ...$('targetColumn').options
    ].map(option => option.value);

    renderFeatureChoices(
        columns,
        $('targetColumn').value
    );
});

function renderPreview(columns, rows) {
    const table = $('previewTable');

    table.innerHTML = `
        <thead>
            <tr>
                ${columns.map(column =>
                    `<th>${escapeHtml(column)}</th>`
                ).join('')}
            </tr>
        </thead>

        <tbody>
            ${rows.map(row => `
                <tr>
                    ${columns.map(column =>
                        `<td>${escapeHtml(row[column] ?? '')}</td>`
                    ).join('')}
                </tr>
            `).join('')}
        </tbody>
    `;
}

// --------------------------------------------------
// CONFIRM DATASET CONFIGURATION
// --------------------------------------------------

$('applyDatasetButton').addEventListener('click', async () => {
    if (!pendingUploadId) {
        setDatasetMessage(
            'Upload a CSV before confirming it.',
            'error'
        );
        return;
    }

    const features = [
        ...$('featureColumns').querySelectorAll('input:checked')
    ].map(input => input.value);

    if (!features.length) {
        setDatasetMessage(
            'Select at least one input feature.',
            'error'
        );
        return;
    }

    const button = $('applyDatasetButton');

    button.disabled = true;
    button.textContent = 'Checking dataset…';

    try {
        const response = await fetch(
            `${API_BASE}/api/dataset/configure`,
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    upload_id: pendingUploadId,
                    target_column: $('targetColumn').value,
                    feature_columns: features
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || 'This dataset could not be used.'
            );
        }

        updateDatasetUI(data, 'upload');

        $('datasetReady').textContent = 'DATASET READY';

        setDatasetMessage(
            `Great! ${data.rows} rows are ready. The input layer has been set to ${data.feature_count} neurons.`,
            'success'
        );

        pendingUploadId = null;

    } catch (error) {
        setDatasetMessage(error.message, 'error');

    } finally {
        button.disabled = false;
        button.textContent = 'Use this dataset';
    }
});

// --------------------------------------------------
// ADVANCED SETTINGS
// --------------------------------------------------

$('advancedToggle').addEventListener('click', () => {
    const fields = $('advancedFields');
    const open = fields.hidden;

    fields.hidden = !open;

    $('advancedToggle').setAttribute(
        'aria-expanded',
        String(open)
    );

    $('advancedToggle').querySelector('span').textContent =
        open ? '－' : '＋';
});

// --------------------------------------------------
// STATUS AND NOTIFICATIONS
// --------------------------------------------------

function toast(message) {
    const element = $('toast');

    element.textContent = message;
    element.classList.add('show');

    setTimeout(() => {
        element.classList.remove('show');
    }, 2600);
}

function setStatus(message, type = '') {
    const element = $('apiStatus');

    element.className = 'api-status ' + type;
    element.innerHTML = `<i></i> ${message}`;
}

// --------------------------------------------------
// LOSS CHART
// --------------------------------------------------

function drawLossChart(values) {
    const canvas = $('lossChart');
    const context = canvas.getContext('2d');

    const ratio = window.devicePixelRatio || 1;

    const width = canvas.clientWidth;
    const height = 160;

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    context.scale(ratio, ratio);
    context.clearRect(0, 0, width, height);

    const padding = {
        left: 34,
        right: 10,
        top: 12,
        bottom: 25
    };

    const maximum = Math.max(...values, 0.00001);
    const minimum = Math.min(...values, 0);

    const points = values.map((value, index) => ({
        x: padding.left +
            (width - padding.left - padding.right) *
            (index / (values.length - 1 || 1)),

        y: padding.top +
            (height - padding.top - padding.bottom) *
            (1 - (value - minimum) / (maximum - minimum || 1))
    }));

    context.strokeStyle = '#34445f';
    context.lineWidth = 1;

    for (let i = 0; i < 4; i++) {
        const y = padding.top +
            i * (height - padding.top - padding.bottom) / 3;

        context.beginPath();
        context.moveTo(padding.left, y);
        context.lineTo(width - padding.right, y);
        context.stroke();
    }

    context.fillStyle = '#8796b0';
    context.font = '10px DM Sans';

    context.fillText(maximum.toFixed(3), 2, padding.top + 4);
    context.fillText('0', 17, height - padding.bottom + 3);

    context.strokeStyle = '#a99aff';
    context.lineWidth = 2.5;

    context.beginPath();

    points.forEach((point, index) => {
        if (index === 0) {
            context.moveTo(point.x, point.y);
        } else {
            context.lineTo(point.x, point.y);
        }
    });

    context.stroke();

    context.lineTo(points.at(-1).x, height - padding.bottom);
    context.lineTo(points[0].x, height - padding.bottom);
    context.closePath();

    context.fillStyle = 'rgba(169,154,255,.10)';
    context.fill();

    context.fillStyle = '#8796b0';
    context.fillText('START', padding.left, height - 5);
    context.fillText('END', width - 35, height - 5);
}

// --------------------------------------------------
// TRAINING
// --------------------------------------------------

$('trainButton').addEventListener('click', async () => {
    const button = $('trainButton');

    button.disabled = true;
    button.textContent = 'Training your network…';

    $('resultState').textContent = 'TRAINING';

    setStatus(
        'The network is practising. This may take a moment.'
    );

    try {
        const body = {
            architecture: [...architecture],
            activation: $('activation').value,
            epochs: Number($('epochs').value),
            learning_rate: Number($('learningRate').value),
            track_interval: 0
        };

        if (
            body.epochs < 1 ||
            body.epochs > 20000 ||
            body.learning_rate <= 0 ||
            body.learning_rate > 1
        ) {
            throw new Error(
                'Check advanced settings: epochs must be 1–20,000 and learning speed must be between 0 and 1.'
            );
        }

        const response = await fetch(
            `${API_BASE}/api/train`,
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(body)
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || `API returned ${response.status}`
            );
        }

        const metrics = data.metrics || {};

        $('emptyResults').hidden = true;
        $('resultsContent').hidden = false;

        $('resultState').textContent = 'COMPLETED';

        const accuracy =
            metrics.test_accuracy ??
            metrics.testing_accuracy ??
            metrics.accuracy ??
            null;

        $('testAccuracy').textContent =
            accuracy === null
                ? '—'
                : `${Number(accuracy).toFixed(1)}%`;

        const trainingAccuracy = metrics.training_accuracy ?? null;

        $('trainingAccuracy').textContent =
            trainingAccuracy === null
                ? '—'
                : `${Number(trainingAccuracy).toFixed(1)}%`;

        const history = data.loss_history || [];

        $('finalLoss').textContent =
            history.length
                ? Number(history[history.length - 1]).toFixed(5)
                : '—';

        if (history.length) {
            lastLossHistory = history;
            drawLossChart(history);
        }

        const randomState = metrics.random_state ?? 'not reported';

        $('resultMessage').textContent =
            `Nice work! Your network completed ${body.epochs.toLocaleString()} practice rounds. ` +
            `Its final loss is ${history.length
                ? Number(history[history.length - 1]).toFixed(5)
                : 'not available'}. ` +
            `This run used random_state ${randomState}. ` +
            `Try training again and compare the results.`;

        setStatus(
            'Training complete — your results are ready.',
            'success'
        );

    } catch (error) {
        setStatus(
            error.message.includes('Failed to fetch')
                ? 'Could not reach the API. Is FastAPI running at 127.0.0.1:8000?'
                : error.message,
            'error'
        );

        $('resultState').textContent = 'NEEDS ATTENTION';

        toast('We could not finish this experiment');

    } finally {
        button.disabled = false;
        button.innerHTML = '▶ &nbsp;Train my network';
    }
});

// --------------------------------------------------
// RESIZE CHART
// --------------------------------------------------

window.addEventListener('resize', () => {
    if (
        $('resultsContent') &&
        !$('resultsContent').hidden &&
        lastLossHistory.length
    ) {
        drawLossChart(lastLossHistory);
    }
});

// --------------------------------------------------
// INITIALISE APPLICATION
// --------------------------------------------------

makeNeuronControls();
renderLesson();
selectDefaultDataset();
