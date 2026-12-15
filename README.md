<div align="center">

<h1>🚀 PROJECTPILOT</h1>

<h3>ONE TOOLBOX. EVERY PYTHON PROJECT.</h3>

<p><b>Your Python Project. One Control Center.</b></p>

<p>🔍 Inspect &nbsp; ⚙️ Analyze &nbsp; 🩺 Diagnose &nbsp; 📊 Report</p>

<p>
<img src="https://img.shields.io/badge/VERSION-0.1.0-6366F1?style=for-the-badge" alt="Version 0.1.0">
<img src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
<img src="https://img.shields.io/badge/LICENSE-MIT-16A34A?style=for-the-badge" alt="MIT License">
<img src="https://img.shields.io/badge/STATUS-ALPHA-EAB308?style=for-the-badge" alt="Alpha">
</p>

<p>
<a href="https://github.com/divyapranjolkar/ProjectPilot">Explore Repository</a> ·
<a href="https://github.com/divyapranjolkar/ProjectPilot/issues">Report an Issue</a>
</p>

<hr>

<p><i>A unified command-line toolkit for understanding and inspecting Python projects.</i></p>

</div>

<h2>🌌 ABOUT PROJECTPILOT</h2>

<p>Managing a Python project involves understanding its structure, dependencies, runtime environment, application entry points, testing framework, and configuration.</p>

<p><b>ProjectPilot brings these inspection workflows together in one command-line toolkit.</b> It helps developers discover project information, identify potential issues, prepare commands, and generate structured reports.</p>

<table>
<tr>
<td align="center" width="25%">
<h2>🔍</h2>
<b>INSPECT</b>
<p><sub>Explore project structure</sub></p>
</td>
<td align="center" width="25%">
<h2>⚙️</h2>
<b>ANALYZE</b>
<p><sub>Understand environments</sub></p>
</td>
<td align="center" width="25%">
<h2>🩺</h2>
<b>DIAGNOSE</b>
<p><sub>Identify potential issues</sub></p>
</td>
<td align="center" width="25%">
<h2>📊</h2>
<b>REPORT</b>
<p><sub>Generate project reports</sub></p>
</td>
</tr>
</table>

<hr>

<h2>⚡ FEATURES</h2>

<table>
<tr>
<td width="50%" valign="top">
<h3>🔍 Project Inspector</h3>
<p>Discover what's inside your Python project.</p>
<ul>
<li>Python source file discovery</li>
<li>Dependency file identification</li>
<li>Virtual environment detection</li>
<li>Directory inspection</li>
<li>Exclusion of common generated directories</li>
</ul>
</td>
<td width="50%" valign="top">
<h3>⚙️ Environment Inspector</h3>
<p>Understand your Python environment.</p>
<ul>
<li>Python runtime detection</li>
<li>Virtual environment discovery</li>
<li>Python executable location</li>
<li>Site-packages discovery</li>
<li>Active environment identification where possible</li>
</ul>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>📦 Dependency Inspector</h3>
<p>Understand package requirements.</p>
<ul>
<li><code>requirements.txt</code> parsing</li>
<li><code>pyproject.toml</code> parsing</li>
<li>PEP 508 environment marker evaluation</li>
<li>Installed package comparison</li>
<li>Missing dependency detection</li>
</ul>
</td>
<td width="50%" valign="top">
<h3>🧩 Execution Discovery</h3>
<p>Discover possible application entry points.</p>
<ul>
<li>Streamlit detection</li>
<li>Flask detection</li>
<li>FastAPI detection</li>
<li>Django detection</li>
<li>Suggested launch command generation</li>
</ul>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>🧪 Test Manager</h3>
<p>Understand your testing setup.</p>
<ul>
<li>Test file discovery</li>
<li><code>unittest</code> detection</li>
<li><code>pytest</code> detection</li>
<li>Test command generation</li>
<li>Execution plan preparation</li>
</ul>
</td>
<td width="50%" valign="top">
<h3>🛡️ Controlled Test Execution</h3>
<p>Keep execution under your control.</p>
<ul>
<li>Explicit execution approval</li>
<li>Test result reporting</li>
<li>Failure reporting</li>
<li>Timeout reporting</li>
<li>No automatic test execution during ordinary inspection</li>
</ul>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>🩺 Diagnostics</h3>
<p>Identify potential project issues.</p>
<ul>
<li>Configuration checks</li>
<li>Error and warning reporting</li>
<li>Informational findings</li>
<li>Context-based recommendations</li>
</ul>
</td>
<td width="50%" valign="top">
<h3>📊 Report Generator</h3>
<p>Convert inspection results into reports.</p>
<ul>
<li>Structured project reports</li>
<li>JSON export</li>
<li>Markdown export</li>
<li>Diagnostic summaries</li>
</ul>
</td>
</tr>
</table>

<hr>

<h2>🔄 HOW IT WORKS</h2>

<p>ProjectPilot follows an inspection-first workflow.</p>

<pre>
             🚀 PYTHON PROJECT
                     |
                     v
             🔍 PROJECT INSPECTION
                     |
        +------------+------------+
        |            |            |
        v            v            v
   ⚙️ Environment  📦 Dependencies  🧩 Entry Points
        |            |            |
        +------------+------------+
                     |
                     v
                🧪 TEST DISCOVERY
                     |
                     v
                🩺 DIAGNOSTICS
                     |
                     v
                📊 PROJECT REPORT
</pre>

<hr>

<h2>🏁 INSTALLATION</h2>

<h3>1. Clone the repository</h3>

<pre><code>git clone https://github.com/divyapranjolkar/ProjectPilot.git
cd ProjectPilot</code></pre>

<h3>2. Create a virtual environment</h3>

<pre><code>python -m venv .venv</code></pre>

<h3>3. Activate the environment</h3>

<p><b>Windows PowerShell</b></p>

<pre><code>.venv\Scripts\Activate.ps1</code></pre>

<p><b>macOS / Linux</b></p>

<pre><code>source .venv/bin/activate</code></pre>

<h3>4. Install ProjectPilot</h3>

<pre><code>python -m pip install -e .</code></pre>

<h3>5. Verify installation</h3>

<pre><code>projectpilot --help</code></pre>

<hr>

<h2>🎮 USAGE — YOUR COMMAND CENTER</h2>

<p>Run ProjectPilot commands from the directory of the Python project you want to inspect.</p>

<table>
<tr>
<th>Command</th>
<th>Purpose</th>
</tr>
<tr><td><code>projectpilot inspect .</code></td><td>🔍 Inspect project structure</td></tr>
<tr><td><code>projectpilot environment .</code></td><td>⚙️ Inspect Python environments</td></tr>
<tr><td><code>projectpilot dependencies .</code></td><td>📦 Inspect dependencies</td></tr>
<tr><td><code>projectpilot discover .</code></td><td>🧩 Discover application entry points</td></tr>
<tr><td><code>projectpilot launch-command .</code></td><td>🚀 Generate suggested launch commands</td></tr>
<tr><td><code>projectpilot tests .</code></td><td>🧪 Discover tests and frameworks</td></tr>
<tr><td><code>projectpilot run-tests .</code></td><td>▶️ Prepare test execution</td></tr>
<tr><td><code>projectpilot diagnose .</code></td><td>🩺 Run project diagnostics</td></tr>
<tr><td><code>projectpilot report .</code></td><td>📊 Generate project reports</td></tr>
</table>

<h3>💻 Command Examples</h3>

<p><b>🔍 Inspect a project</b></p>
<pre><code>projectpilot inspect .</code></pre>

<p><b>📦 Check dependencies</b></p>
<pre><code>projectpilot dependencies .</code></pre>

<p><b>🧪 Discover tests</b></p>
<pre><code>projectpilot tests .</code></pre>

<p><b>🩺 Run diagnostics</b></p>
<pre><code>projectpilot diagnose .</code></pre>

<p><b>▶️ Execute tests with explicit approval</b></p>
<pre><code>projectpilot run-tests . --approve</code></pre>

<p><b>📊 Generate a JSON report</b></p>
<pre><code>projectpilot report . --output reports/project_report.json --format json</code></pre>

<hr>

<h2>🏗️ PROJECT STRUCTURE</h2>

<pre>
ProjectPilot/
│
├── src/
│   └── projectpilot/
│       ├── __init__.py
│       ├── cli.py
│       ├── inspector.py
│       ├── environment.py
│       ├── dependencies.py
│       ├── execution.py
│       ├── test_manager.py
│       ├── test_executor.py
│       ├── diagnostics.py
│       └── report_generator.py
│
├── tests/
│   ├── test_inspector.py
│   ├── test_environment.py
│   ├── test_dependencies.py
│   ├── test_execution.py
│   ├── test_framework_detection.py
│   ├── test_test_executor.py
│   ├── test_diagnostics.py
│   └── test_report_generator.py
│
├── reports/
├── examples/
├── pyproject.toml
├── README.md
├── LICENSE
└── .gitignore
</pre>

<hr>

<h2>🧪 RUN THE TEST SUITE</h2>

<p>Verify the ProjectPilot test suite from the repository root.</p>

<pre><code>$env:PYTHONPATH = "$PWD\src"
python -m unittest discover -s tests -v</code></pre>

<hr>

<h2>🔐 SAFETY FIRST</h2>

<p>ProjectPilot is designed around controlled inspection and explicit execution.</p>

<table>
<tr><th>Principle</th><th>Description</th></tr>
<tr><td>🔍 Inspection First</td><td>Understand the project before taking action.</td></tr>
<tr><td>✋ Explicit Approval</td><td>Require approval before executing tests.</td></tr>
<tr><td>🚫 No Automatic App Execution</td><td>Discovering an entry point does not automatically run it.</td></tr>
<tr><td>📋 Transparent Findings</td><td>Report detected conditions and recommendations.</td></tr>
<tr><td>⚠️ Honest Diagnostics</td><td>Do not claim every issue can be automatically fixed.</td></tr>
</table>

<blockquote>
<b>Security note:</b> Approved test execution is not sandboxed. Tests can access files, networks, and resources available to the current operating-system account.
</blockquote>

<hr>

<h2>🗺️ FUTURE DEVELOPMENT</h2>

<ul>
<li>🔎 Expanded project and framework detection</li>
<li>📦 Additional dependency-file support</li>
<li>🩺 Improved diagnostic coverage</li>
<li>📊 Enhanced reporting capabilities</li>
<li>🧪 Expanded automated test coverage</li>
<li>🖥️ Potential graphical interface</li>
</ul>

<p><sub>These are development directions, not claims of currently implemented functionality.</sub></p>

<hr>

<h2>🤝 CONTRIBUTING</h2>

<p>Contributions, bug reports, and feature suggestions are welcome.</p>

<ol>
<li>Fork the repository.</li>
<li>Create a feature branch.</li>
<li>Make your changes.</li>
<li>Run the test suite.</li>
<li>Submit a pull request.</li>
</ol>

<p>
🐛 <a href="https://github.com/divyapranjolkar/ProjectPilot/issues">Report an issue</a><br>
💡 <a href="https://github.com/divyapranjolkar/ProjectPilot/issues">Suggest an improvement</a>
</p>

<hr>

<h2>📜 LICENSE</h2>

<p>ProjectPilot is open-source software released under the <b>MIT License</b>.</p>

<p>See <a href="LICENSE">LICENSE</a> for details.</p>

<hr>

<div align="center">

<h1>🚀 PROJECTPILOT</h1>

<h3>Navigate your Python projects with confidence.</h3>

<p><b>ONE TOOLBOX. EVERY PYTHON PROJECT.</b></p>

<a href="https://github.com/divyapranjolkar/ProjectPilot">
<img src="https://img.shields.io/badge/EXPLORE_PROJECTPILOT-6366F1?style=for-the-badge&logo=github&logoColor=white" alt="Explore ProjectPilot">
</a>

<p><sub>Built for developers who want to understand their projects better.</sub></p>

</div>
