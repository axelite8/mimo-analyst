## 📊 MiMo Data Analyst

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![MiMo](https://img.shields.io/badge/Powered%20by-MiMo-orange)

> Natural language data analysis powered by **Xiaomi MiMo AI**. Upload CSV files, ask questions in plain English, and get instant analysis with charts.

### ✨ Features

- **CSV Upload** — Drag and drop CSV, TSV, or Excel files
- **Natural Language Queries** — Ask questions about your data in plain English
- **Auto Code Generation** — MiMo generates pandas/matplotlib code for each query
- **Interactive Charts** — Automatic visualization generation
- **Quick Actions** — One-click common analyses (statistics, distributions, correlations)
- **Chat Interface** — Conversational analysis with full history
- **Export** — Download your analysis history

### 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your MiMo API key

# Launch the app
streamlit run main.py
```

### 📖 Example Questions

- *"What are the top 5 products by revenue?"*
- *"Show me the distribution of customer ages"*
- *"What's the correlation between price and quantity?"*
- *"Plot monthly sales trends as a line chart"*
- *"Find outliers in the dataset"*
- *"Segment customers by purchase behavior"*

### ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `MIMO_API_KEY` | — | Your MiMo API key |
| `MIMO_BASE_URL` | `https://api.xiaomimo.com/v1` | API base URL |
| `MIMO_MODEL` | `mimopro/mimo-v2.5` | Chat model for code generation |

### 🔒 Security Note

Generated code is executed in a sandboxed environment. Only `pandas`, `matplotlib`, and basic Python builtins are available. File system access is restricted.

### 📄 License

MIT © Xiaomi MiMo Showcase
