 <div align="center">

<h1>🚀 PROJECTPILOT</h1>

<h3>ONE TOOLBOX. EVERY PYTHON PROJECT.</h3>

<p><b>Your Python Project. One Control Center.</b></p>

<p>🛠️ Create &nbsp; 🔍 Inspect &nbsp; ⚙️ Analyze &nbsp; 🩺 Diagnose &nbsp; 📊 Report</p>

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

<p><i>A unified command-line toolkit for creating, understanding, and inspecting Python projects.</i></p>

</div>

<h2>🌌 ABOUT PROJECTPILOT</h2>

<p>Starting and managing a Python project involves creating its structure, configuring its environment, understanding dependencies, discovering application entry points, managing tests, and identifying potential issues.</p>

<p><b>ProjectPilot brings these workflows together in one command-line toolkit.</b> It helps developers create new Python projects, inspect existing projects, discover project information, identify potential issues, prepare commands, and generate structured reports.</p>

<table>
<tr>
<td align="center" width="25%">
<h2>🛠️</h2>
<b>CREATE</b>
<p><sub>Generate Python projects</sub></p>
</td>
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
<h3>🛠️ Python Project Creator</h3>
<p>Create a ready-to-use Python project structure.</p>
<ul>
<li>Project directory generation</li>
<li>Starter <code>main.py</code> file</li>
<li>Starter unit test</li>
<li><code>pyproject.toml</code> generation</li>
<li>README and <code>.gitignore</code> generation</li>
<li>Optional virtual environment creation</li>
<li>Existing-directory protection</li>
<li>Cleanup of partially created projects after failure</li>
</ul>
</td>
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
</tr>
<tr>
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
</tr>
<tr>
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
</tr>
<tr>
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
</tr>
<tr>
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
<td width="50%" valign="top">
<h3>🔒 Controlled Workflows</h3>
<p>Keep project operations predictable.</p>
<ul>
<li>No automatic third-party dependency installation during project creation</li>
<li>No automatic application execution</li>
<li>Existing project directories are not overwritten by the creator</li>
<li>Explicit approval for test execution</li>
</ul>
</td>
</tr>
</table>

<hr>

<h2>🔄 HOW IT WORKS</h2>

<p>ProjectPilot supports two primary workflows: creating a new project and inspecting an existing one.</p>

<pre>
                 🚀 PROJECTPILOT
                        |
             +----------+----------+
             |                     |
             v                     v
       🛠️ CREATE              🔍 INSPECT
       NEW PROJECT            EXISTING PROJECT
             |                     |
             v                     v
       📁 Project Files       ⚙️ Environment
       🧪 Starter Tests       📦 Dependencies
       ⚙️ Virtual Env         🧩 Entry Points
             |                     |
             |                     v
             |                🧪 TEST DISCOVERY
             |                     |
             |                     v
             |                🩺 DIAGNOSTICS
             |                     |
             +----------+----------+
                        |
                        v
                  📊 REPORTING
</pre>

<hr>

<h2>🏁 INSTALLATION</h2>

<h3>Option 1: Clone the repository</h3>

<h4>1. Clone the repository</h4>

<pre><code>git clone https://github.com/divyapranjolkar/ProjectPilot.git
cd ProjectPilot</code></pre>

<h4>2. Create a virtual environment</h4>

<pre><code>python -m venv .venv</code></pre>

<h4>3. Activate the environment</h4>

<p><b>Windows PowerShell</b></p>

<pre><code>.venv\Scripts\Activate.ps1</code></pre>

<p><b>macOS / Linux</b></p>

<pre><code>source .venv/bin/activate</code></pre>

<h4>4. Install ProjectPilot</h4>

<pre><code>python -m pip install -e .</code></pre>

<h4>5. Verify installation</h4>

<pre><code>projectpilot --help</code></pre>

<h3>Option 2: Install directly from GitHub</h3>

<p>If you do not want to clone the repository, you can install ProjectPilot directly from GitHub.</p>

<pre><code>python -m venv .venv</code></pre>

<p><b>Windows PowerShell</b></p>

<pre><code>.venv\Scripts\Activate.ps1</code></pre>

<p><b>macOS / Linux</b></p>

<pre><code>source .venv/bin/activate</code></pre>

<p>Install ProjectPilot:</p>

<pre><code>python -m pip install git+https://github.com/divyapranjolkar/ProjectPilot.git</code></pre>

<p>Verify:</p>

<pre><code>projectpilot --help</code></pre>

<hr>

<h2>🎮 USAGE — YOUR COMMAND CENTER</h2>

<p>ProjectPilot can create a new Python project or inspect an existing one.</p>

<h3>🛠️ Create a new Python project</h3>

<p>Create a project with a virtual environment:</p>

<pre><code>projectpilot create my-project</code></pre>

<p>Create a project without a virtual environment:</p>

<pre><code>projectpilot create my-project --no-venv</code></pre>

<p><b>Generated project structure:</b></p>

<pre>
my-project/
│
├── .venv/              # Created by default
├── tests/
│   └── test_main.py
├── main.py
├── pyproject.toml
├── README.md
└── .gitignore
</pre>

<p><b>Enter the generated project:</b></p>

<pre><code>cd my-project</code></pre>

<p><b>Activate its virtual environment in Windows PowerShell:</b></p>

<pre><code>.\.venv\Scripts\Activate.ps1</code></pre>

<p><b>Activate its virtual environment on macOS / Linux:</b></p>

<pre><code>source .venv/bin/activate</code></pre>

<p><b>Run the starter application:</b></p>

<pre><code>python main.py</code></pre>

<p><b>Run the starter tests:</b></p>

<pre><code>python -m unittest discover -s tests -v</code></pre>

<p><b>Project creation behaviour:</b></p>

<ul>
<li>ProjectPilot stops if the destination directory already exists.</li>
<li>A virtual environment is created by default.</li>
<li>Use <code>--no-venv</code> to skip virtual environment creation.</li>
<li>Third-party packages are not automatically installed into the generated project.</li>
<li>If creation fails, ProjectPilot attempts to remove the partially created project directory.</li>
<li>ProjectPilot prints activation instructions; it cannot activate a virtual environment in the parent PowerShell session automatically.</li>
</ul>

<h3>🔍 Inspect an existing Python project</h3>

<p>Run ProjectPilot commands from the directory of the Python project you want to inspect.</p>

<table>
<tr>
<th>Command</th>
<th>Purpose</th>
</tr>
<tr><td><code>projectpilot create my-project</code></td><td>🛠️ Create a new Python project</td></tr>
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
│       ├── project_creator.py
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
│   ├── test_test_executor.py
│   ├── test_diagnostics.py
│   ├── test_report_generator.py
│   └── test_project_creator.py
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

<p>ProjectPilot is designed around controlled project creation, inspection, and explicit execution.</p>

<table>
<tr><th>Principle</th><th>Description</th></tr>
<tr><td>🔍 Inspection First</td><td>Understand the project before taking action.</td></tr>
<tr><td>✋ Explicit Approval</td><td>Require approval before executing tests.</td></tr>
<tr><td>🚫 No Automatic App Execution</td><td>Discovering an entry point does not automatically run it.</td></tr>
<tr><td>📁 No Overwriting</td><td>Project creation stops if the destination directory already exists.</td></tr>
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

<h3>Navigate and create your Python projects with confidence.</h3>

<p><b>ONE TOOLBOX. EVERY PYTHON PROJECT.</b></p>

<a href="https://github.com/divyapranjolkar/ProjectPilot">
<img src="https://img.shields.io/badge/EXPLORE_PROJECTPILOT-6366F1?style=for-the-badge&logo=github&logoColor=white" alt="Explore ProjectPilot">
</a>

<p><sub>Built for developers who want to create and understand their projects better.</sub></p>

</div>
