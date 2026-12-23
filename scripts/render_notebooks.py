"""Render selected public notebooks as static pages without executing code."""

from __future__ import annotations

import html
import hashlib
import json
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parents[1]
OWNER = "YuxuanZhao-Econ"
CV_URL = "https://drive.google.com/file/d/1hKJYm6inek4VeRyEN-rtgEuaotzOOa-E/view?usp=sharing"

# Homepage subsection each repository's notebooks are listed under.
CATEGORIES = {
    "DeepLearningMacro": "Deep learning for macroeconomics",
    "sequence_space_jacobian": "Sequence-space Jacobians",
    "KS1998": "Krusell–Smith method",
    "HANK": "Krusell–Smith method",
}

# Notebooks listed on the Deep Learning Foundations page instead of the homepage.
FOUNDATIONS_URL = "/notebooks/deep-learning-macro/foundations/"
FOUNDATIONS = {
    "notebooks/deep-learning-macro/intro-to-deep-learning/index.html",
    "notebooks/deep-learning-macro/grokking/index.html",
    "notebooks/deep-learning-macro/text-classification/index.html",
    "notebooks/deep-learning-macro/neural-architectures/index.html",
}


@dataclass(frozen=True)
class NotebookPage:
    repository: str
    source_path: str
    output_path: str
    title: str
    description: str
    local_source_path: str | None = None
    source_link: str | None = None

    @property
    def source_url(self) -> str:
        if self.source_link:
            return self.source_link
        return f"https://github.com/{OWNER}/{self.repository}/blob/main/{self.source_path}"

    @property
    def raw_url(self) -> str:
        return f"https://raw.githubusercontent.com/{OWNER}/{self.repository}/main/{self.source_path}"


NOTEBOOKS = (
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/Intro_DL.ipynb",
        output_path="notebooks/deep-learning-macro/intro-to-deep-learning/index.html",
        title="Intro to Deep Learning",
        description="Neural-network foundations and applications to macroeconomic models.",
    ),
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/RBC.ipynb",
        output_path="notebooks/deep-learning-macro/rbc-model/index.html",
        title="Deep Learning for an RBC Model",
        description="An RBC model with the Euler-equation deep-learning method of Maliar et al. (2021).",
    ),
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/KS1998.ipynb",
        output_path="notebooks/deep-learning-macro/krusell-smith/index.html",
        title="Deep Learning for the Krusell–Smith Model",
        description="The Krusell–Smith (1998) model with the deep-learning method of Maliar et al. (2021).",
        local_source_path="notebooks/deep-learning-macro/krusell-smith/KS1998.ipynb",
    ),
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/Intro_NLP_Part1_Sentiment.ipynb",
        output_path="notebooks/deep-learning-macro/text-classification/index.html",
        title="Intro to NLP",
        description="Learning the basics of NLP through sentiment classification of IMDb movie reviews.",
        local_source_path="notebooks/deep-learning-macro/text-classification/Intro_NLP_Part1_Sentiment.ipynb",
        source_link="/notebooks/deep-learning-macro/text-classification/Intro_NLP_Part1_Sentiment.ipynb",
    ),
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/Intro_NLP_Part2_Sequence_Models.ipynb",
        output_path="notebooks/deep-learning-macro/neural-architectures/index.html",
        title="Neural Architectures for NLP",
        description="RNN, LSTM, Transformer, and fine-tuning a pretrained BERT model.",
        local_source_path="notebooks/deep-learning-macro/neural-architectures/Intro_NLP_Part2_Sequence_Models.ipynb",
        source_link="/notebooks/deep-learning-macro/neural-architectures/Intro_NLP_Part2_Sequence_Models.ipynb",
    ),
    NotebookPage(
        repository="DeepLearningMacro",
        source_path="notebooks/Grokking.ipynb",
        output_path="notebooks/deep-learning-macro/grokking/index.html",
        title="Grokking",
        description="A small neural network that memorizes modular addition first and learns the rule much later.",
        local_source_path="notebooks/deep-learning-macro/grokking/Grokking.ipynb",
        source_link="https://github.com/YuxuanZhao-Econ/YuxuanZhao-Econ.github.io/blob/main/notebooks/deep-learning-macro/grokking/Grokking.ipynb",
    ),
    NotebookPage(
        repository="sequence_space_jacobian",
        source_path="notebooks/KS1998.ipynb",
        output_path="notebooks/sequence-space-jacobian/krusell-smith/index.html",
        title="Krusell–Smith Model with Sequence-Space Jacobians",
        description="The Krusell–Smith (1998) model, with news shocks and the fake news algorithm.",
    ),
    NotebookPage(
        repository="sequence_space_jacobian",
        source_path="notebooks/RBC.ipynb",
        output_path="notebooks/sequence-space-jacobian/rbc-model/index.html",
        title="RBC Model with Sequence-Space Jacobians",
        description="An introductory sequence-space Jacobian solver for the RBC model, built from scratch.",
    ),
    NotebookPage(
        repository="sequence_space_jacobian",
        source_path="notebooks/HANK.ipynb",
        output_path="notebooks/sequence-space-jacobian/hank/index.html",
        title="HANK Model with Sequence-Space Jacobians",
        description="A one-asset HANK model with TFP and monetary-policy shocks.",
        local_source_path="notebooks/sequence-space-jacobian/hank/HANK.ipynb",
    ),
    NotebookPage(
        repository="sequence_space_jacobian",
        source_path="notebooks/KMV_HANK.ipynb",
        output_path="notebooks/sequence-space-jacobian/kmv-hank/index.html",
        title="Two-Asset HANK Model with Sequence-Space Jacobians",
        description="The two-asset HANK model of Kaplan, Moll, and Violante (2018).",
        local_source_path="notebooks/sequence-space-jacobian/kmv-hank/KMV_HANK.ipynb",
    ),
    NotebookPage(
        repository="HANK",
        source_path="notebooks/HANK.ipynb",
        output_path="notebooks/hank/index.html",
        title="Solving a HANK Model",
        description="A one-asset HANK model with aggregate TFP and monetary-policy shocks.",
    ),
    NotebookPage(
        repository="HANK",
        source_path="notebooks/RANK.ipynb",
        output_path="notebooks/rank/index.html",
        title="Solving a RANK Model",
        description="A representative-agent New Keynesian (RANK) model.",
    ),
    NotebookPage(
        repository="KS1998",
        source_path="notebooks/KS1998_Solver.ipynb",
        output_path="notebooks/ks1998/solver/index.html",
        title="Krusell–Smith (1998) Solver",
        description="The Krusell–Smith (1998) model with value function iteration.",
    ),
)


def download_notebook(page: NotebookPage):
    if page.local_source_path:
        raw = (ROOT / page.local_source_path).read_text(encoding="utf-8")
    else:
        request = urllib.request.Request(
            page.raw_url,
            headers={"User-Agent": "Yuxuan-Zhao-notebook-publisher"},
        )
        with urllib.request.urlopen(request, timeout=90) as response:
            raw = response.read().decode("utf-8")

    # Older notebooks may not contain cell IDs. Assign stable IDs before
    # nbformat validation so unchanged notebooks render identically every run.
    payload = json.loads(raw)
    for index, cell in enumerate(payload.get("cells", [])):
        if cell.get("id"):
            continue
        source = cell.get("source", "")
        if isinstance(source, list):
            source = "".join(source)
        fingerprint = f"{index}\0{cell.get('cell_type', '')}\0{source}"
        digest = hashlib.sha1(fingerprint.encode("utf-8")).hexdigest()[:12]
        cell["id"] = f"cell-{digest}"

    return nbformat.reads(json.dumps(payload, ensure_ascii=False), as_version=4)


def remove_duplicate_title(notebook) -> None:
    for cell in notebook.cells:
        if cell.cell_type != "markdown":
            continue
        lines = cell.source.splitlines()
        first_content = next((i for i, line in enumerate(lines) if line.strip()), None)
        if first_content is not None and lines[first_content].lstrip().startswith("# "):
            del lines[first_content]
            cell.source = "\n".join(lines).lstrip()
        break


def notebook_body(notebook) -> tuple[str, str]:
    exporter = HTMLExporter(template_name="basic")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    exporter.anchor_link_text = ""
    body, resources = exporter.from_notebook_node(notebook)
    inline_css = "\n".join(resources.get("inlining", {}).get("css", []))
    return body, inline_css


def render_page(page: NotebookPage, body: str, inline_css: str, language: str) -> str:
    title = html.escape(page.title)
    description = html.escape(page.description)
    description_attr = html.escape(page.description, quote=True)
    if page.output_path in FOUNDATIONS:
        category = parent_label = "Deep learning foundations"
        parent_url = FOUNDATIONS_URL
    else:
        category = html.escape(CATEGORIES.get(page.repository, page.repository))
        parent_label = "Computational methods"
        parent_url = "/#computational-methods"
    source_url = html.escape(page.source_url, quote=True)
    canonical = f"https://www.yuxuan-zhao.com/{page.output_path.removesuffix('index.html')}"
    language_label = html.escape(language or "Julia")

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="{description_attr}" />
    <meta name="theme-color" content="#fdfcf8" />
    <link rel="canonical" href="{canonical}" />
    <link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml" />
    <script>
      (function () {{
        try {{
          var t = localStorage.getItem('theme');
          if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
        }} catch (e) {{}}
      }})();
    </script>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet" />
    <style>{inline_css}</style>
    <link rel="stylesheet" href="/notebooks/notebook.css" />
    <script>
      window.MathJax = {{ tex: {{ inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], macros: {{ Chi: '\\\\mathrm{{X}}' }} }}, options: {{ skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }} }};
    </script>
    <script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js" defer></script>
    <script src="/notebooks/notebook.js" defer></script>
    <title>{title} — Yuxuan Zhao</title>
  </head>
  <body class="notebook-page">
    <button type="button" class="theme-switch" role="switch" aria-checked="false" aria-label="Dark mode" data-theme-toggle>
      <span class="theme-switch-knob" aria-hidden="true">
        <svg class="icon-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>
        <svg class="icon-moon" viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
      </span>
    </button>
        <a class="skip-link" href="#notebook-content">Skip to notebook</a>
    <nav class="topnav" aria-label="Site">
      <a class="home" href="/">Yuxuan Zhao</a><span>·</span><a href="/#education">Education</a><span>·</span><a href="/#computational-methods">Computational Methods</a><span>·</span><a href="/#research">Research</a><span>·</span><a href="/#teaching">Teaching</a><span>·</span><a href="{CV_URL}" target="_blank" rel="noreferrer">CV</a>
    </nav>

    <main class="notebook-shell">
      <header class="notebook-title-block">
        <p class="notebook-repository">{category}</p>
        <h1>{title}</h1>
        <p class="notebook-description">{description}</p>
        <p class="notebook-meta">{language_label}</p>
        <nav class="notebook-utility" aria-label="Notebook links">
          <a href="{parent_url}">← {parent_label}</a>
          <span aria-hidden="true">·</span>
          <a href="{source_url}" target="_blank" rel="noreferrer">View source ↗</a>
        </nav>
      </header>

      <article class="notebook-content" id="notebook-content">
{body}
      </article>
    </main>

    <footer class="notebook-footer">
      <div><span>Yuxuan Zhao · Minneapolis</span><a href="{parent_url}">{parent_label} ↑</a></div>
    </footer>

    <script>
      (function () {{
        var root = document.documentElement;
        var media = window.matchMedia('(prefers-color-scheme: dark)');
        var button = document.querySelector('[data-theme-toggle]');
        function current() {{ return root.getAttribute('data-theme') || (media.matches ? 'dark' : 'light'); }}
        function label() {{
          button.setAttribute('aria-checked', String(current() === 'dark'));
        }}
        button.addEventListener('click', function () {{
          var next = current() === 'dark' ? 'light' : 'dark';
          root.setAttribute('data-theme', next);
          try {{ localStorage.setItem('theme', next); }} catch (e) {{}}
          label();
        }});
        media.addEventListener('change', label);
        label();
      }})();
    </script>
  </body>
</html>
"""


def main() -> int:
    requested = set(sys.argv[1:])
    selected = [page for page in NOTEBOOKS if not requested or page.output_path in requested]
    missing = requested.difference(page.output_path for page in selected)
    if missing:
        print(f"Unknown notebook output path(s): {', '.join(sorted(missing))}", file=sys.stderr)
        return 2

    for page in selected:
        print(f"Rendering {page.repository}/{page.source_path}")
        notebook = download_notebook(page)
        remove_duplicate_title(notebook)
        body, inline_css = notebook_body(notebook)
        kernel = notebook.metadata.get("kernelspec", {}).get("display_name", "Julia")
        language = kernel.split()[0] if kernel else "Julia"
        output = ROOT / page.output_path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render_page(page, body, inline_css, language), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
